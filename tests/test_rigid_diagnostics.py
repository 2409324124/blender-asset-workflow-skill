"""Headless CLI, evaluated motion, real GLB round trip and six-pass pixel regressions."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from blender_executable import resolve_blender

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "blender-asset-workflow" / "scripts"
FIXTURE = Path(__file__).with_name("diagnostic_fixture.py")
BLENDER = resolve_blender()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blender(script, *args, fails=None):
    cmd = [BLENDER, "-b", "--factory-startup", "-Y", "-noaudio", "--python-exit-code", "2",
           "--python", str(script), "--", *map(str, args)]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, errors="replace", timeout=150)
    if fails is not None:
        if result.returncode == 2 and fails in result.stdout:
            return
    elif result.returncode == 0:
        return
    raise AssertionError(f"{script.name} returned {result.returncode}, expected {fails!r}\n"
                         + result.stdout[-1800:])


@unittest.skipUnless(BLENDER, "Set BLENDER for saved-asset and motion checks")
class DiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix="rigid checks ")
        cls.addClassCleanup(tmp.cleanup)
        cls.folder = Path(tmp.name)
        blender(FIXTURE, "build", cls.folder)
        cls.hashes = {p: digest(p) for p in cls.folder.iterdir() if p.suffix in (".blend", ".glb")}
        data = (cls.folder / "fold.glb").read_bytes()
        gltf = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])
        cls.clip = gltf["animations"][0]["name"]

    def tearDown(self):
        for path, original in self.hashes.items():
            self.assertEqual(digest(path), original)

    def report(self, helper, name, config=None, src="chart.blend", glb=None, fails=None):
        report = self.folder / f"{name}.json"
        args = ["--source", self.folder / src, "--report", report]
        if config is not None:
            spec = self.folder / f"{name}.contract.json"
            spec.write_text(json.dumps(config), encoding="utf-8")
            args += ["--keys" if helper == "part_manifest" else "--config", spec]
        if glb:
            args += ["--glb", self.folder / glb]
        blender(SCRIPTS / f"{helper}.py", *args, fails=fails)
        if report.exists():
            return json.loads(report.read_text(encoding="utf-8"))
        self.assertIsNotNone(fails)

    def test_manifest_parent_owner_and_whitelist(self):
        result = self.report("part_manifest", "inventory", {"label": "label_local"})
        parts = {row["name"]: row for row in result["parts"]}
        row = parts["Chart"]
        self.assertEqual(row["id"], "tab:orange")
        self.assertEqual(row["label"], "表面")
        self.assertEqual(row["role"], "color reference")
        self.assertEqual(row["parent_id"], parts["Pin"]["id"])
        self.assertEqual(row["motion_candidate_id"], parts["Pin"]["id"])
        self.assertEqual(row["declared_owner"], "Pin")
        self.assertEqual(row["authored"]["quads"], 6)
        self.assertNotIn("skip this metadata", json.dumps(result))
        self.assertNotIn(str(self.folder), json.dumps(result))
        self.assertIn("Hidden", parts)
        self.assertIn("Guide", parts)
        self.report("part_manifest", "collision", src="slip.blend", fails="duplicate part ID")
        self.assertFalse((self.folder / "collision.json").exists())
        previous = self.folder / "inventory.json"
        saved = digest(previous)
        self.report("part_manifest", "inventory", fails="FileExistsError")
        self.assertEqual(saved, digest(previous))

    def test_manifest_glb(self):
        manifest = self.report("part_manifest", "imported", src="fold.glb")
        self.assertIn("tab:orange", {row["id"] for row in manifest["parts"]})
        self.assertEqual(manifest["source"]["sha256"], digest(self.folder / "fold.glb"))

    def hinge(self):
        return {"part": "Chart", "mount": "Carrier", "vertex": 0,
                "axis": [[.25, 0, 0], [.25, 1, 1]],
                "samples": [[0, 0], [15, 35], [30, 0], [45, -20], [60, 0]],
                "angle_tolerance_deg": .04, "distance_tolerance": .0001}

    def test_oblique_hinge_in_moving_parent(self):
        cfg = self.hinge()
        result = self.report("hinge_audit", "joint", cfg)
        self.assertTrue(result["passed"])
        self.assertAlmostEqual(result["samples"][3]["measured_deg"], -20, places=3)
        cfg["clip"] = self.clip
        cfg["samples"] = [[f/30, a] for f, a in cfg["samples"]]
        del cfg["vertex"]
        cfg["marker"] = [0, 0, 0]
        self.assertTrue(self.report("hinge_audit", "imported-joint", cfg, "fold.glb")["passed"])

    def test_select_only_the_requested_clip(self):
        cfg = self.hinge()
        cfg["samples"] = [[f/30, a] for f, a in cfg["samples"]]
        for clip, error in (("Carrier", "hinge travel"), ("Pin", None)):
            result = self.report("hinge_audit", "split-" + clip,
                                 {**cfg, "clip": clip}, "split.glb", fails=error)
            self.assertEqual(result["passed"], error is None)

    def test_unkeyed_parent_uses_node_rest_instead_of_first_clip(self):
        cfg = self.motion()
        cfg.update(clip="Pin", nodes=[{"source": "Carrier", "motion": "fixed"},
                                     {"source": "Chart"}])
        good = self.report("export_motion_audit", "offset", cfg, "right-rest.blend", "offset.glb")
        self.assertTrue(good["passed"])
        stale = self.report("export_motion_audit", "wrong", cfg, "wrong-rest.blend",
                            "offset.glb", fails="exported motion differs")
        self.assertAlmostEqual(stale["nodes"][0]["max_position_error"], 5, places=4)

    def test_reversed_axis_and_translation_on_return(self):
        cfg = self.hinge()
        bad = self.report("hinge_audit", "slide", cfg, src="slip.blend", fails="hinge travel")
        self.assertIn("axis_drift", bad["samples"][-1]["failures"])
        cfg["axis"].reverse()
        bad = self.report("hinge_audit", "reversed", cfg, fails="hinge travel")
        self.assertIn("angle_error_deg", bad["samples"][1]["failures"])

    def test_degenerate_contracts_are_rejected(self):
        cfg = self.hinge()
        for tag, edit, issue in [
            ("zero", {"axis": [[0, 0, 0]] * 2}, "hinge endpoints"),
            ("nan", {"angle_tolerance_deg": float("nan")}, "invalid positive"),
            ("flat", {"samples": [[0, 0], [15, 0], [60, 0]]}, "excursion"),
            ("miss", {"part": "Typo"}, "missing scene object"),
            ("overlap", {"samples": [[0, 0], [0, 35], [30, 0]]}, "frames must increase"),
        ]:
            with self.subTest(tag=tag):
                self.report("hinge_audit", tag, {**cfg, **edit}, fails=issue)

    def motion(self):
        return {"clip": self.clip, "samples": [[f, f/30] for f in (0, 15, 30, 45, 60)],
                "nodes": [{"source": "Pin", "space": "local", "target_parent": "Carrier"},
                          {"source": "Chart"}, {"source": "Blue", "space": "local", "motion": "fixed"}],
                "position_tolerance": .0001, "basis_tolerance": .0001}

    def test_roundtrip_at_different_frame_rates(self):
        result = self.report("export_motion_audit", "roundtrip", self.motion(), glb="fold.glb")
        self.assertTrue(result["passed"])
        self.assertTrue(result["nodes"][1]["target_moved"])
        self.assertFalse(result["nodes"][2]["target_moved"])

    def test_missing_clip_node_and_stale_export(self):
        cfg = self.motion()
        for tag, edit, glb, issue in [
            ("static", {}, "still.glb", "no imported object tracks"),
            ("wrong-clip", {"clip": "Absent"}, "fold.glb", "no imported object tracks"),
            ("off-end", {"samples": [[0, 0], [60, 7]]}, "fold.glb", "outside the imported clip"),
            ("missing", {"nodes": [{"source": "Chart", "target": "Gone"}]},
             "fold.glb", "missing scene object"),
            ("reparented", {"nodes": [{"source": "Chart", "target_parent": "Carrier"}]},
             "fold.glb", "unexpected exported parent"),
        ]:
            with self.subTest(tag=tag):
                bad = self.report("export_motion_audit", tag, {**cfg, **edit}, glb=glb, fails=issue)
                self.assertFalse(bad["passed"])
        bad = self.report("export_motion_audit", "stale", cfg, src="slip.blend",
                          glb="fold.glb", fails="exported motion differs")
        self.assertIn("pose_mismatch", bad["nodes"][0]["failures"])
        bad = self.report("export_motion_audit", "stationary",
                          {**cfg, "nodes": [{"source": "Chart", "space": "local"}]},
                          glb="fold.glb", fails="exported motion differs")
        self.assertIn("target_motion_mismatch", bad["nodes"][0]["failures"])

    def test_static_pose_has_no_motion_verdict(self):
        config = {"pose_frame": 0, "nodes": [{"source": "Chart"}],
                  "position_tolerance": .0001, "basis_tolerance": .0001}
        pose = self.report("export_motion_audit", "pose", config, glb="still.glb")
        self.assertEqual(pose["mode"], "pose_only")
        self.assertNotIn("target_moved", pose["nodes"][0])
        bad = {**config, "rebase": {"basis": [[0, 0, 0]] * 3, "offset": [0, 0, 0]}}
        self.report("export_motion_audit", "singular", bad, glb="still.glb", fails="proper rotation")

    def test_explicit_world_basis_rebuilds_a_locator_without_relaxing_tolerances(self):
        pose = {"pose_frame": 0, "nodes": [{"source": "Carrier", "target_parent": None}],
                "position_tolerance": .0001, "basis_tolerance": .0001}
        original = self.report("export_motion_audit", "uncorrected", pose,
                               "right-rest.blend", "still.glb", fails="exported motion differs")
        self.assertAlmostEqual(original["nodes"][0]["max_position_error"], 5)
        pose["rebase"] = {"basis": [[0, -1, 0], [1, 0, 0], [0, 0, 1]], "offset": [0, -5, 0]}
        aligned = self.report("export_motion_audit", "aligned", pose, "right-rest.blend", "still.glb")
        self.assertTrue(aligned["passed"])
        self.assertTrue(aligned["rebased"])

    def test_rotated_child_under_scaled_parent_keeps_its_projected_shape(self):
        out = self.folder / "affine"
        blender(SCRIPTS / "surface_diagnosis.py", "--source", self.folder / "affine.blend",
                "--output-dir", out, "--center", "0", "0", "0", "--width", "6",
                "--direction", "0", "0", "1", "--size", "160", "96", "--samples", "3")
        blender(FIXTURE, "footprint", out)

    def test_oversized_set_dressing_requires_an_explicit_choice(self):
        folder = self.folder / "framed"
        project = self.folder / "studio.blend"
        args = ["--source", project, "--size", "160", "96", "--samples", "3",
                "--direction", "0", "-1", "1", "--frame", "0"]
        script = SCRIPTS / "surface_diagnosis.py"
        blender(script, *args, "--output-dir", folder, "--exclude", "Backdrop")
        result = json.loads((folder / "diagnosis.json").read_text(encoding="utf-8"))
        self.assertEqual(result["excluded"], ["Backdrop"])
        self.assertLess(result["camera"]["ortho_scale"], 6)
        self.assertEqual(result["mesh_count"], 3)
        blender(FIXTURE, "inspect", folder)
        blender(script, *args, "--output-dir", self.folder / "typo", "--exclude", "Typo",
                fails="missing scene object")

    def test_material_passes_preserve_source_and_frame(self):
        folder = self.folder / "passes"
        args = ["--source", self.folder / "chart.blend", "--output-dir", folder,
                "--direction", "0", "-1", "1", "--size", "160", "96", "--samples", "3"]
        script = SCRIPTS / "surface_diagnosis.py"
        blender(script, *args)
        info = json.loads((folder / "diagnosis.json").read_text(encoding="utf-8"))
        self.assertEqual(info["mesh_count"], 3)
        self.assertEqual(info["no_active_uv"], ["Block"])
        self.assertEqual(len(info["images"]), 6)
        for record in info["images"].values():
            file = folder / record["file"]
            self.assertEqual(digest(file), record["sha256"])
            self.assertNotIn(str(self.folder).encode(), file.read_bytes())
        blender(FIXTURE, "inspect", folder)
        blender(script, *args, fails="FileExistsError")
        blender(script, "--source", self.folder / "chart.blend",
                "--output-dir", self.folder / "empty", "--only", "Hidden",
                fails="requested mesh hidden")
        blender(script, "--source", self.folder / "chart.blend",
                "--output-dir", self.folder / "guide", "--only", "Guide",
                fails="requested mesh hidden")
