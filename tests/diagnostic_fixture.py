"""Build a disposable folding color chart from primitives, or examine its render passes."""
import json
from math import radians
import struct
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector


def cube(name, parent, location, scale):
    bpy.ops.mesh.primitive_cube_add(size=2)
    obj = bpy.context.object
    obj.name, obj.parent, obj.location, obj.scale = name, parent, location, scale
    return obj


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    return mat


def offset_rest(folder):
    """Keep the animation samples, making the carrier's rest distinct from its first key."""
    raw = (folder / "split.glb").read_bytes()
    end = 20 + struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:end])
    carrier = next(n for n in doc["nodes"] if n.get("name") == "Carrier")
    carrier["translation"] = [5, 0, 0]
    doc["animations"].sort(key=lambda a: a["name"])
    assert [a["name"] for a in doc["animations"]] == ["Carrier", "Pin"]
    payload = json.dumps(doc).encode("utf-8")
    payload += b" " * (-len(payload) % 4)
    total = 20 + len(payload) + len(raw) - end
    header = struct.pack("<4sIII4s", b"glTF", 2, total, len(payload), b"JSON")
    (folder / "offset.glb").write_bytes(header + payload + raw[end:])


def build(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end, scene.render.fps = 0, 60, 30
    base = empty("Carrier")
    pin = empty("Pin", base)
    pin.location = (.25, 0, 0)
    chart = cube("Chart", pin, (.85, 0, 0), (.68, .52, .15))
    chart["part_id"], chart["motion_owner"] = "tab:orange", "Pin"
    chart["part_role"] = "color reference"
    chart["label_local"] = "表面"
    chart["unrelated"] = "skip this metadata"
    chart.data.materials.append(material("Red", (1, 0, 0)))
    marker = cube("Blue", pin, (.85, 0, .22), (.3, .22, .065))
    marker.data.materials.append(material("Blue", (0, 0, 1)))
    block = cube("Block", base, (-.36, 0, 0), (.32, .37, .1))
    block.data.uv_layers.remove(block.data.uv_layers[0])
    block.data.materials.append(material("Green", (0, 1, 0)))
    hidden = cube("Hidden", None, (100, 100, 100), (1, 1, 1))
    hidden.hide_render = True
    hidden.hide_set(True)
    pin.rotation_mode = "QUATERNION"
    for frame, degrees in [(0, 0), (15, 35), (30, 0), (45, -20), (60, 0)]:
        scene.frame_set(frame)
        base.location = (degrees / 60, 0, 0)
        base.keyframe_insert(data_path="location")
        pin.rotation_quaternion = Quaternion(Vector((0, 1, 1)).normalized(), radians(degrees))
        pin.keyframe_insert(data_path="rotation_quaternion")
    scene.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=str(folder / "fold.glb"), export_format="GLB",
                              export_animation_mode="SCENE", export_anim_scene_split_object=False,
                              export_animations=True,
                              export_force_sampling=True, export_extras=True, use_visible=True)
    bpy.ops.export_scene.gltf(filepath=str(folder / "split.glb"), export_format="GLB",
                              export_animation_mode="SCENE", export_anim_scene_split_object=True,
                              export_animations=True, export_force_sampling=True, use_visible=True)
    bpy.ops.export_scene.gltf(filepath=str(folder / "still.glb"), export_format="GLB",
                              export_animations=False, export_extras=True, use_visible=True)
    # Exercise linked base colors, a normal input and two distinct slots on one mesh.
    mat = marker.data.materials[0]
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    color = tree.nodes.new("ShaderNodeRGB")
    color.outputs[0].default_value = (0, 0, 1, 1)
    tree.links.new(color.outputs[0], shader.inputs["Base Color"])
    normal = tree.nodes.new("ShaderNodeNormalMap")
    normal.inputs["Color"].default_value = (.99, .55, .55, 1)
    tree.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    chart.data.materials.append(block.data.materials[0])
    for p in chart.data.polygons:
        if p.normal.y < -.5:
            p.material_index = 1
    # A guide is linked only under a render-disabled parent. The block also has a visible path.
    disabled = bpy.data.collections.new("Helpers")
    disabled.hide_render = True
    nested = bpy.data.collections.new("Nested")
    scene.collection.children.link(disabled)
    disabled.children.link(nested)
    guide = cube("Guide", None, (-170, 0, 30), (8, 4, 2))
    nested.objects.link(guide)
    scene.collection.objects.unlink(guide)
    nested.objects.link(block)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "chart.blend"))
    # The Pin clip has no keys for Carrier, so only the node's rest position applies.
    offset_rest(folder)
    carrier_action = base.animation_data.action
    base.animation_data.action = None
    base.location = (0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "wrong-rest.blend"), copy=True)
    base.location = (5, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "right-rest.blend"), copy=True)
    base.animation_data.action = carrier_action
    scene.frame_set(0)
    # A broken version translates the pin while rotating it, changing the hinge line.
    for frame, slip in [(0, 0), (15, .15), (30, .15), (45, 0), (60, .08)]:
        pin.location.x = .25 + slip
        pin.keyframe_insert("location", frame=frame)
    marker["part_id"] = chart["part_id"]
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "slip.blend"))
    cube("Backdrop", None, (0, 0, -1), (150, 150, .05))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "studio.blend"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    stretch = empty("Stretch")
    stretch.scale.x = 2
    tile = cube("Tilt", stretch, (0, 0, 0), (.8, .6, .1))
    tile.rotation_euler.z = radians(45)
    tile.data.materials.append(material("Red", (1, 0, 0)))
    # Real hierarchies can have several empty levels above all renderable objects.
    master = bpy.context.scene.collection
    group = bpy.data.collections.new("Folder")
    inner = bpy.data.collections.new("Assets")
    master.children.link(group)
    group.children.link(inner)
    for obj in list(master.objects):
        inner.objects.link(obj)
        master.objects.unlink(obj)
    assert not master.objects and not group.objects
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "affine.blend"))


def inspect(folder):
    # Read actual pixels through Blender. No external image library is needed.
    images = {}
    for name in ("base_color", "uv", "white", "lit", "no_normal", "normal"):
        image = bpy.data.images.load(str(folder / (name + ".png")))
        assert tuple(image.size) == (160, 96)
        data = list(image.pixels)
        images[name] = list(zip(data[0::4], data[1::4], data[2::4]))
    for i in range(3):
        assert sum(rgb[i] > .75 and sum(rgb) - rgb[i] < .16
                   for rgb in images["base_color"]) > 20, i
    assert sum(r > .8 and g < .1 and b > .8 for r, g, b in images["uv"]) > 50
    assert sum(max(rgb) - min(rgb) > .1 for rgb in images["normal"]) > 100
    assert sum(abs(a[2] - b[2]) > .04 for a, b in zip(images["lit"], images["no_normal"])) > 20
    assert sum(max(rgb) - min(rgb) > .1 for rgb in images["white"]) < 20


def footprint(folder):
    image = bpy.data.images.load(str(folder / "base_color.png"))
    red = list(image.pixels)[::4]
    points = [(j % 160, j // 160) for j, r in enumerate(red) if r > .8]
    # A top-down orthographic view has 160/6 pixels per unit.
    # The rotated rectangle spans sqrt(2) * (0.8 + 0.6) in Y and twice that in X.
    for i, extent in enumerate((106, 53)):
        axis = [p[i] for p in points]
        observed = max(axis) - min(axis) + 1
        assert abs(observed - extent) <= 2, (observed, extent)


if __name__ == "__main__":
    command, destination = sys.argv[sys.argv.index("--") + 1:]
    {"build": build, "inspect": inspect, "footprint": footprint}[command](Path(destination))
