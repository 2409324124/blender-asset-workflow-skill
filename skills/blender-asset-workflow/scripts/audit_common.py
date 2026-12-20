"""Shared, local-only Blender CLI helpers for saved mesh assets and object motion."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def arguments(description, *, config=False, pair=False, images=False):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--source", required=True, type=Path, help="Saved .blend or .glb")
    if images:
        parser.add_argument("--output-dir", required=True, type=Path, help="New directory")
    else:
        parser.add_argument("--report", required=True, type=Path, help="New JSON file")
    if pair:
        parser.add_argument("--glb", required=True, type=Path, help="Actual exported GLB")
    if config:
        parser.add_argument("--config", required=True, type=Path, help="Local JSON contract")
    return parser


def parse(parser):
    if not bpy.app.background:
        parser.error("Run in a separate background Blender instance")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    out = args.output_dir if hasattr(args, "output_dir") else args.report
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    if not out.parent.is_dir():
        raise FileNotFoundError(out.parent)
    return args


def write_json(path, report):
    text = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    with path.open("x", encoding="utf-8") as f:
        f.write(text + "\n")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def evidence(path):
    return {"blender": bpy.app.version_string, "format": path.suffix.lower(),
            "sha256": sha256(path)}


def config(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate field: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def fields(data, required, optional=()):
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    missing = set(required) - data.keys()
    extra = data.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"missing fields {sorted(missing)}, unknown fields {sorted(extra)}")


def number(value, *, positive=False):
    if (isinstance(value, bool) or not isinstance(value, (float, int))
            or not math.isfinite(value) or (positive and value <= 0)):
        raise ValueError(f"invalid {'positive ' if positive else ''}number: {value!r}")
    return value


def vector(values):
    if not isinstance(values, (list, tuple)) or len(values) != 3:
        raise ValueError("expected three coordinates")
    result = Vector([number(v) for v in values])
    if not all(math.isfinite(v) for v in result):
        raise ValueError("coordinates must fit the Blender vector range")
    return result


def samples(rows):
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("provide at least two sample pairs")
    last = -math.inf
    for pair in rows:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("each sample must be a pair")
        frame, value = map(number, pair)
        if frame <= last:
            raise ValueError("source frames must increase")
        last = frame
        yield frame, value


def import_glb(path, reset_pose):
    """Capture local rest TRS before the importer automatically plays the first clip."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon = bpy.context.preferences.addons.get("io_scene_gltf2")
    prefs = addon.preferences if addon else None
    # Blender 4.5 only records gltf2_animation_rest with the animation UI enabled.
    # Use the bundled importer's option in this background process, never save preferences.
    enable = (reset_pose and hasattr(prefs, "animation_ui") and not prefs.animation_ui
              and not hasattr(bpy.types.Object, "gltf2_animation_rest"))
    if enable:
        prefs.animation_ui = True
    try:
        result = bpy.ops.import_scene.gltf(filepath=str(path))
        if "FINISHED" not in result:
            raise ValueError("GLB import failed")
        if reset_pose:
            for obj in bpy.context.scene.objects:
                ad = obj.animation_data
                if not ad or not ad.nla_tracks:
                    continue
                if not hasattr(obj, "gltf2_animation_rest") or not obj.is_property_set("gltf2_animation_rest"):
                    raise ValueError(f"importer did not preserve local rest pose for {obj.name}")
                ad.action = None
                ad.use_nla = False
                obj.matrix_basis = obj.gltf2_animation_rest
    finally:
        if enable:
            prefs.animation_ui = False


def load(path, *, reset_pose=False):
    path = path.resolve(strict=True)
    if path.suffix.lower() == ".blend":
        result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        if "FINISHED" not in result:
            raise ValueError("BLEND load failed")
    elif path.suffix.lower() == ".glb":
        import_glb(path, reset_pose)
    else:
        raise ValueError("only .blend and .glb are supported")
    return bpy.context.scene


def select_clip(scene, name):
    """Select the named glTF import's stashed actions, including multi-object slots."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("supply a nonempty GLB clip name")
    spans = []
    for obj in scene.objects:
        ad = obj.animation_data
        if not ad:
            continue
        track = ad.nla_tracks.get(name)
        if not track:
            continue
        if len(track.strips) != 1 or not track.strips[0].action:
            raise ValueError(f"ambiguous stashed action on {obj.name}")
        strip = track.strips[0]
        ad.action = strip.action
        if hasattr(strip, "action_slot"):
            ad.action_slot = strip.action_slot
        spans.append(tuple(strip.action.frame_range))
    if not spans:
        raise ValueError(f"no imported object tracks for clip {name!r}")
    return min(s[0] for s in spans), max(s[1] for s in spans)


def set_frame(scene, frame, span=None):
    if span and not span[0] - 1e-4 <= frame <= span[1] + 1e-4:
        raise ValueError(f"sample {frame} outside the imported clip {span}")
    base = math.floor(number(frame))
    scene.frame_set(base, subframe=frame - base)
    if abs(scene.frame_current + scene.frame_subframe - frame) > 1e-4:
        raise ValueError("sample outside Blender timeline")
    return bpy.context.evaluated_depsgraph_get()


def find(scene, name):
    if not isinstance(name, str) or not name or name not in scene.objects:
        raise ValueError(f"missing scene object: {name!r}")
    obj = scene.objects[name]
    if obj.name not in bpy.context.view_layer.objects:
        raise ValueError(f"excluded from active view layer: {name!r}")
    return obj


def world(obj, deps):
    result = obj.evaluated_get(deps).matrix_world.copy()
    if not all(math.isfinite(v) for row in result for v in row):
        raise ValueError(f"nonfinite transform: {obj.name}")
    return result
