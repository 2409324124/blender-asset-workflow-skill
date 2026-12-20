"""Compare selected rigid object transforms in a saved .blend and an actual reimported GLB."""
from pathlib import Path
import sys

from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_common as audit


def validate(spec):
    audit.fields(spec, ["nodes", "position_tolerance", "basis_tolerance"],
                 ["pose_frame", "clip", "samples", "rebase"])
    pose = "pose_frame" in spec
    if pose:
        if "clip" in spec or "samples" in spec:
            raise ValueError("choose either a single pose or a named clip")
        times = [(audit.number(spec["pose_frame"]), 0)]
    else:
        if not isinstance(spec.get("clip"), str) or not spec["clip"].strip() or "samples" not in spec:
            raise ValueError("animation checks require clip and samples")
        times = list(audit.samples(spec["samples"]))
        if times[0][1] < 0 or any(b[1] <= a[1] for a, b in zip(times, times[1:])):
            raise ValueError("GLB seconds must be nonnegative and strictly increasing")
    for k in ("position_tolerance", "basis_tolerance"):
        audit.number(spec[k], positive=True)
    nodes = spec["nodes"]
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("specify at least one node mapping")
    targets = set()
    for node in nodes:
        audit.fields(node, ["source"], ["target", "space", "motion", "target_parent"])
        target = node.get("target", node["source"])
        for name in (node["source"], target):
            if not isinstance(name, str) or not name.strip():
                raise ValueError("mapped object names must be nonempty strings")
        if target in targets:
            raise ValueError(f"duplicate target {target}")
        targets.add(target)
        if node.get("space", "world") not in ("world", "local"):
            raise ValueError("space must be world or local")
        if "rebase" in spec and node.get("space") == "local":
            raise ValueError("rebase requires world-space mappings")
        if "motion" in node and (pose or node["motion"] not in ("moving", "fixed")):
            raise ValueError("only clips accept motion: moving or fixed")
    if not pose and all(node.get("motion") == "fixed" for node in nodes):
        raise ValueError("a clip comparison needs at least one moving node")
    return times


def capture(scene, nodes, times, exported=False, span=None):
    objects = []
    for node in nodes:
        name = node.get("target", node["source"]) if exported else node["source"]
        obj = audit.find(scene, name)
        parent = obj.parent.name if obj.parent else None
        if exported and "target_parent" in node and parent != node["target_parent"]:
            raise ValueError(f"unexpected exported parent for {name}: {parent}")
        objects.append(obj)
    rows = []
    for time in times:
        deps = audit.set_frame(scene, time, span)
        sample = []
        for obj, node in zip(objects, nodes):
            matrix = audit.world(obj, deps)
            if node.get("space") == "local" and obj.parent:
                matrix = audit.world(obj.parent, deps).inverted() @ matrix
            sample.append(matrix)
        rows.append(sample)
    return rows


def rebase(rows, transform):
    """Convert both object and world axes when the exporter rebakes local geometry."""
    audit.fields(transform, ["basis", "offset"])
    rows3 = transform["basis"]
    if not isinstance(rows3, list) or len(rows3) != 3:
        raise ValueError("expected three basis rows")
    rotation = Matrix([audit.vector(row) for row in rows3])
    inverse = rotation.transposed()
    residual = inverse @ rotation - Matrix.Identity(3)
    if max(col.length for col in residual.col) > 1e-5 or rotation.determinant() < 0:
        raise ValueError("rebase basis requires a proper rotation")
    left = rotation.to_4x4()
    left.translation = audit.vector(transform["offset"])
    right = inverse.to_4x4()
    return [[left @ matrix @ right for matrix in row] for row in rows]


def errors(a, b):
    delta = a - b
    return delta.translation.length, max(col.length for col in delta.to_3x3().col)


def compare(spec, times, native, exported):
    pt, bt = spec["position_tolerance"], spec["basis_tolerance"]
    results = []
    for i, node in enumerate(spec["nodes"]):
        original = [row[i] for row in native]
        delivery = [row[i] for row in exported]

        def moved(poses):
            return any(p > pt or b > bt for p, b in (errors(m, poses[0]) for m in poses[1:]))

        diff = [errors(a, b) for a, b in zip(original, delivery)]
        failures = [j for j, (p, b) in enumerate(diff) if not (p <= pt and b <= bt)]
        problems = ["pose_mismatch"] if failures else []
        result = {"source": node["source"], "target": node.get("target", node["source"]),
                  "space": node.get("space", "world"), "failures": problems,
                  "max_position_error": max(p for p, _ in diff),
                  "max_basis_error": max(b for _, b in diff), "mismatch_count": len(failures)}
        if failures:
            result["first_mismatch"] = times[failures[0]]
        if "clip" in spec:
            expected = node.get("motion", "moving")
            result["expectation"] = expected
            for key, track in (("source", original), ("target", delivery)):
                observed = moved(track)
                result[key + "_moved"] = observed
                if observed != (expected == "moving"):
                    problems.append(f"{key}_motion_mismatch")
        results.append(result)
    return results


def check(args, spec, times):
    # Keep only plain numeric matrices. Loading the GLB invalidates all native RNA references.
    scene = audit.load(args.source)
    native = capture(scene, spec["nodes"], [f for f, _ in times])
    if "rebase" in spec:
        native = rebase(native, spec["rebase"])
    scene = audit.load(args.glb, reset_pose="clip" in spec)
    if "clip" in spec:
        span = audit.select_clip(scene, spec["clip"])
        frames = [second * scene.render.fps / scene.render.fps_base for _, second in times]
    else:
        span = None
        frames = [0]
    exported = capture(scene, spec["nodes"], frames, True, span)
    return compare(spec, times, native, exported)


def main():
    args = audit.parse(audit.arguments(__doc__, config=True, pair=True))
    if args.source.suffix.lower() != ".blend" or args.glb.suffix.lower() != ".glb":
        raise ValueError("expected a native .blend and exported .glb")
    spec = audit.config(args.config)
    times = validate(spec)
    result = {"source": audit.evidence(args.source), "target": audit.evidence(args.glb),
              "contract_sha256": audit.sha256(args.config), "passed": False,
              "mode": "clip" if "clip" in spec else "pose_only", "clip": spec.get("clip"),
              "rebased": "rebase" in spec,
              "sample_count": len(times), "position_tolerance": spec["position_tolerance"],
              "basis_tolerance": spec["basis_tolerance"],
              "scope": "Sampled Blender object transforms only. No mesh, bone or engine guarantees."}
    try:
        rows = check(args, spec, times)
        result.update(nodes=rows, passed=all(not row["failures"] for row in rows))
    except (RuntimeError, ValueError) as exc:
        result["error"] = str(exc)
        audit.write_json(args.report, result)
        raise
    audit.write_json(args.report, result)
    if not result["passed"]:
        raise RuntimeError("exported motion differs from contract, see report")


if __name__ == "__main__":
    main()
