"""Render aligned material diagnostics from a saved asset in a disposable scene."""
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_common as audit
from png_privacy import clean_bytes
from white_preview import fit_orthographic_camera

PASSES = ("white", "base_color", "uv", "normal", "no_normal", "lit")


def principled(material):
    """Only a top-level direct Principled surface has unambiguous diagnostic inputs."""
    if material and material.use_nodes:
        output = material.node_tree.get_output_node("CYCLES")
        if output and output.inputs["Surface"].is_linked:
            node = output.inputs["Surface"].links[0].from_node
            if node.type == "BSDF_PRINCIPLED" and not node.mute:
                return node
    return None


def variant(original, mode, has_uv):
    if mode == "lit" and original:
        return original
    mat = original.copy() if original else bpy.data.materials.new("Default")
    shader = principled(mat)
    if mode == "no_normal":
        if shader:
            tree = mat.node_tree
            for key in ("Normal", "Coat Normal"):
                if key in shader.inputs:
                    for link in list(shader.inputs[key].links):
                        tree.links.remove(link)
        return mat

    mat.use_nodes = True
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    output = tree.get_output_node("CYCLES") or nodes.new("ShaderNodeOutputMaterial")
    if mode == "white":
        surface = nodes.new("ShaderNodeBsdfDiffuse")
        surface.inputs["Color"].default_value = (.74, .74, .74, 1)
    else:
        surface = nodes.new("ShaderNodeEmission")
        color = surface.inputs["Color"]
        if mode == "base_color":
            if shader:
                base = shader.inputs["Base Color"]
                if base.is_linked:
                    link(base.links[0].from_socket, color)
                else:
                    color.default_value = base.default_value
            else:
                color.default_value = mat.diffuse_color
        if mode == "uv":
            if has_uv:
                checker = nodes.new("ShaderNodeTexChecker")
                checker.inputs["Scale"].default_value = 24
                link(nodes.new("ShaderNodeTexCoord").outputs["UV"], checker.inputs["Vector"])
                link(checker.outputs["Color"], color)
            else:
                color.default_value = (1, 0, 1, 1)
        if mode == "normal":
            socket = shader.inputs["Normal"] if shader else None
            normal = (socket.links[0].from_socket if socket and socket.is_linked
                      else nodes.new("ShaderNodeNewGeometry").outputs["Normal"])
            encode = nodes.new("ShaderNodeVectorMath")
            encode.operation = "MULTIPLY_ADD"
            for i in (1, 2):
                encode.inputs[i].default_value = (.5, .5, .5)
            link(normal, encode.inputs[0])
            link(encode.outputs[0], color)

    result = surface.outputs[0]
    if shader:
        alpha = shader.inputs["Alpha"]
        if alpha.is_linked or alpha.default_value < 1:
            mix = nodes.new("ShaderNodeMixShader")
            if alpha.is_linked:
                link(alpha.links[0].from_socket, mix.inputs[0])
            else:
                mix.inputs[0].default_value = alpha.default_value
            link(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
            link(result, mix.inputs[2])
            result = mix.outputs[0]
    link(result, output.inputs["Surface"])
    return mat


def renderable(layer):
    """A link through any visible collection path suffices, including nested collections."""
    # is_visible can be false for a collection with no direct objects but visible children.
    if (layer.exclude or layer.collection.hide_render or layer.collection.hide_viewport
            or layer.hide_viewport or layer.holdout or layer.indirect_only):
        return
    yield from layer.collection.objects
    for child in layer.children:
        yield from renderable(child)


def snapshot(scene, source, names, excluded):
    """Freeze evaluated, visible meshes once. Never assign materials on original data."""
    for name in names | excluded:
        if audit.find(source, name).type != "MESH":
            raise ValueError(f"expected mesh filter: {name}")
    deps = bpy.context.evaluated_depsgraph_get()
    meshes, points = [], []
    # Preserve shear from rotated children of non-uniformly scaled parents.
    # Assigning matrix_world to a standalone object would silently decompose it into TRS.
    anchor = bpy.data.objects.new("Diagnostic frame", None)
    scene.collection.objects.link(anchor)
    members = set(renderable(bpy.context.view_layer.layer_collection))
    for obj in source.objects:
        if obj not in members or obj.type != "MESH" or obj.hide_render or not obj.visible_get():
            continue
        if obj.name in excluded or (names and obj.name not in names):
            continue
        ev = obj.evaluated_get(deps)
        if not ev.data.polygons:
            continue
        data = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
        mats = [slot.material for slot in ev.material_slots] or [None]
        # Clearing the slots also clears face-to-material assignments.
        if not data.materials:
            data.materials.append(None)
        if len(mats) != len(data.materials):
            raise ValueError(f"could not preserve material slots for {obj.name}")
        copy = bpy.data.objects.new("Diagnostic mesh", data)
        scene.collection.objects.link(copy)
        copy.parent = anchor
        copy.matrix_parent_inverse = audit.world(obj, deps)
        points.extend(ev.matrix_world @ Vector(p) for p in ev.bound_box)
        meshes.append((obj.name, data, mats, any(u.active_render for u in data.uv_layers)))
    if set(names) - {name for name, *_ in meshes}:
        raise ValueError("requested mesh hidden, empty or unsupported")
    if not points or not all(math.isfinite(k) for p in points for k in p):
        raise ValueError("require finite visible mesh bounds")
    return meshes, points


def stage(scene, args, points):
    low, high = [Vector([fn(p[i] for p in points) for i in range(3)]) for fn in (min, max)]
    diameter = (high - low).length
    if diameter <= 0:
        raise ValueError("degenerate bounds")
    center = audit.vector(args.center) if args.center else (low + high) / 2
    distance = max((p - center).length for p in points)
    direction = audit.vector(args.direction)
    if direction.length == 0:
        raise ValueError("camera direction must be nonzero")

    def place(data, vector):
        obj = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(obj)
        obj.location = center + vector.normalized() * (2 * distance)
        obj.rotation_euler = (-vector).to_track_quat("-Z", "Y").to_euler()
        return obj

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.seed = 23
    scene.cycles.use_adaptive_sampling = False
    scene.render.resolution_x, scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.use_compositing = scene.render.use_sequencer = False
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Neutral")
    scene.world.color = (.12, .12, .12)
    cam = place(bpy.data.cameras.new("Review lens"), direction)
    cam.data.type = "ORTHO"
    cam.data.clip_start = max(distance * .0001, .00001)
    cam.data.clip_end = 5 * distance
    scene.camera = cam
    with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0]):
        scene.view_layers[0].update()
        fit_orthographic_camera(scene, cam, points, margin=1.10)
        if args.width is not None:
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = audit.number(args.width, positive=True)
    for offset, energy, size in (((-.3, -.7, 1), 34, .67), ((.7, .55, .45), 15, .3)):
        lamp = bpy.data.lights.new("Softbox", "AREA")
        lamp.energy, lamp.size = energy * distance**2, size * distance
        place(lamp, Vector(offset))
    return {"center": list(center), "direction": list(direction.normalized()),
            "ortho_scale": cam.data.ortho_scale, "size": args.size,
            "matrix": [list(row) for row in cam.matrix_world]}


def main():
    parser = audit.arguments(__doc__, images=True)
    parser.add_argument("--size", type=int, nargs=2, default=[480, 320])
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--frame", type=float)
    parser.add_argument("--direction", nargs=3, type=float, default=[1, -2, 1])
    parser.add_argument("--center", nargs=3, type=float)
    parser.add_argument("--width", type=float)
    filters = parser.add_mutually_exclusive_group()
    filters.add_argument("--only", action="append", default=[], help="Exact mesh, repeatable")
    filters.add_argument("--exclude", action="append", default=[], help="Omit named set dressing")
    args = audit.parse(parser)
    if not all(32 <= n <= 4096 for n in args.size) or not 1 <= args.samples <= 256:
        parser.error("each image dimension must be 32..4096 and samples 1..256")
    if bool(args.center) != (args.width is not None):
        parser.error("supply both --center and --width for a fixed crop")
    source = audit.load(args.source)
    if args.frame is not None:
        audit.set_frame(source, args.frame)
    scene = bpy.data.scenes.new("Surface diagnostics")
    meshes, points = snapshot(scene, source, set(args.only), set(args.exclude))
    camera = stage(scene, args, points)
    args.output_dir.mkdir()
    report = {"source": audit.evidence(args.source), "mesh_count": len(meshes), "camera": camera,
              "frame": source.frame_current + source.frame_subframe, "samples": args.samples,
              "only": args.only, "excluded": args.exclude,
              "no_active_uv": [n for n, _, _, uv in meshes if not uv],
              "fallback_materials": sorted({m.name if m else "(empty)" for _, _, mats, _ in meshes
                                            for m in mats if not principled(m)}),
              "scope": "Visible mesh snapshot and direct Principled inputs. Inspect the pixels.",
              "images": {}}
    with TemporaryDirectory(dir=args.output_dir) as tmp:
        for mode in PASSES:
            scene.cycles.use_denoising = mode in {"lit", "no_normal", "white"}
            cache = {}
            for _, data, mats, uv in meshes:
                for i, mat in enumerate(mats):
                    key = (mat, uv)
                    if key not in cache:
                        cache[key] = variant(mat, mode, uv)
                    data.materials[i] = cache[key]
            path = Path(tmp) / (mode + ".png")
            scene.render.filepath = str(path.resolve())
            bpy.ops.render.render(scene=scene.name, write_still=True)
            dst = args.output_dir / path.name
            clean = clean_bytes(path.read_bytes())
            with dst.open("xb") as f:
                f.write(clean)
            report["images"][mode] = {"file": path.name, "sha256": audit.sha256(dst)}
    audit.write_json(args.output_dir / "diagnosis.json", report)


if __name__ == "__main__":
    main()
