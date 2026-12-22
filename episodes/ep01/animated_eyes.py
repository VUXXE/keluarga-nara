"""Episode 1 eye rigs. The lids slide over an iris in head-local coordinates.
All maps are packed and the controls use ordinary Blender drivers.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree


# Eye centres and radii in the cast's expression mesh space (metres).
# Nara has a shaded ruby iris. The adults use two flat tones each.
STYLES = {
    "nara": (.046, .078, .0284, .0320, ((.12, .009, .026), (.54, .023, .062), (.93, .19, .093))),
    "ibu":  (.053, .087, .0285, .0305, ((.225, .045, .022), (.615, .16, .054))),
    "ayah": (.060, .180, .0278, .0280, ((.147, .052, .015), (.47, .195, .047))),
}


def iris_map(who, colors):
    """Nara has a heart, Ibu a four-point star and Ayah a diamond."""
    size = 512
    axis = ((np.arange(size, dtype=np.float32) + .5) / size - .5) * 3.2
    x, z = np.meshgrid(axis, axis)
    rgba = np.ones((size, size, 4), dtype=np.float32)
    rgb = rgba[:, :, :3]
    rgb[:] = (.97, .969, .94)
    if who == "nara":
        r = np.hypot(x / .596, z / .851)
        rgb[r < 1] = (.022, .006, .014)
        ramp = np.clip(.86 - z, 0, 1)[..., None]
        light = np.clip(-z * 2.45 - .63 + .39 * x**2, 0, 1)[..., None]
        iris = (1 - ramp) * colors[0] + ramp * colors[1]
        iris = (1 - light) * iris + light * colors[2]
        rgb[r < .865] = iris[r < .865]
        u, v = (x + .016) / .317, (z - .043) / (.84 * .317)
        rgb[(u*u + v*v - 1)**3 < u*u * v**3] = 1
        rgb[np.hypot(x + .286, z - .491) < .075] = 1
        label = "Hati"
    else:
        r = np.hypot(x / .598, z / .851)
        rgb[r < 1] = (.017, .005, .008)
        rgb[r < .848] = colors[0]
        rgb[(r < .848) & (z < -.443 + .68*x*x)] = colors[1]
        u, v = np.abs(x / .355), np.abs((z - .057) / .416)
        if who == "ibu":
            rgb[u**.70 + v**.70 < 1] = 1
            label = "Bintang"
        else:
            rgb[u + v < .97] = 1
            label = "Wajik"
    img = bpy.data.images.new(f"{label} • {who}", width=size, height=size)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def drive(socket, arm, formula, **controls):
    driver = socket.driver_add("value" if isinstance(socket, bpy.types.ShapeKey) else "default_value").driver
    driver.type = "SCRIPTED"
    for variable, control in controls.items():
        var = driver.variables.new()
        var.name = variable
        var.type = "SINGLE_PROP"
        var.targets[0].id = arm
        bone = "Mata" if control in arm.pose.bones["Mata"] else "Emosi"
        var.targets[0].data_path = f'pose.bones["{bone}"]["{control}"]'
    driver.expression = formula


def eye_material(who, arm):
    mat = bpy.data.materials.new(f"Mata • {who}")
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Specular IOR Level"].default_value = .08
    bsdf.inputs["Roughness"].default_value = .78
    bsdf.inputs["Emission Strength"].default_value = .68

    def node(kind, x, y=200):
        item = tree.nodes.new("ShaderNode" + kind)
        item.location = (x, y)
        return item

    # Object coordinates stay fixed while the lid mesh changes shape.
    coords = node("TexCoord", -1330)
    split = node("SeparateXYZ", -1110)
    tree.links.new(coords.outputs["Object"], split.inputs[0])
    uv = node("CombineXYZ", -644)
    for axis, pos, neg, weight, i in [
        ("X", "LookRight", "LookLeft", .36, 0),
        ("Z", "LookDown", "LookUp", .39, 1),
    ]:
        offset = node("Math", -907, 260 - i * 210)
        offset.operation = "MULTIPLY_ADD"
        tree.links.new(split.outputs[axis], offset.inputs[0])
        offset.inputs[1].default_value = 1 / 3.2
        drive(offset.inputs[2], arm, f"0.5+{weight / 3.2}*(a-b)", a=pos, b=neg)
        tree.links.new(offset.outputs[0], uv.inputs[i])
    tex = node("TexImage", -450)
    tex.image = iris_map(who, STYLES[who][-1])
    tex.extension = "EXTEND"
    tree.links.new(uv.outputs[0], tex.inputs[0])
    for channel in ("Base Color", "Emission Color"):
        tree.links.new(tex.outputs["Color"], bsdf.inputs[channel])
    return mat


def build_eye(who, arm, face, surface, mat, side):
    cx, cz, rx, rz, _ = STYLES[who]
    sign = 1 if side == "L" else -1
    vertices, closed, wide, faces, slots = [], [], [], [], []

    def point(u, v, depth):
        x, z = sign * (cx + u * rx), cz + v * rz
        hit = surface.ray_cast((x, -.35, z), (0, 1, 0))[0]
        if hit is None:
            raise ValueError(f"Missing face surface for {who} {side} at {x}, {z}")
        # Blend towards a tangent plane so the moving lid stays clear
        # of the hard ridge between the cheek and forehead.
        front = surface.ray_cast((x, -.35, cz), (0, 1, 0))[0].y
        slope = .06 if who == "ayah" else .155
        tangent = front - slope * (z - cz)
        return (sign * u, min(hit.y, .84*tangent + .16*hit.y) - depth, v)

    def vertex(u, v, shut, surprise, depth):
        vertices.append(point(u, v, depth))
        closed.append(point(u, shut, depth))
        wide.append(point(u, surprise, depth))

    def strip(rows, material):
        start = len(vertices)
        for i, pair in enumerate(rows):
            for p in pair:
                vertex(*p)
            if i:
                k = start + i * 2
                quad = (k-2, k, k+1, k-1)
                faces.append(quad if sign > 0 else quad[::-1])
                slots.append(material)

    # Lids converge on the same arc. The iris never squashes during a blink.
    white, upper, lower = [], [], []
    for i in range(41):
        t = math.pi * i / 40
        u, h = -math.cos(t), math.sin(t)
        tilt = .087 * u
        top, bottom = tilt + .93 * h, tilt - .86 * h**.73
        shut = .41 * h*h - .11 + tilt
        thick = .051 + .111 * h + .023 * u
        white.append([(u, bottom, shut, bottom - .105*h, .0019),
                      (u, top, shut, top + .14*h, .0019)])
        upper.append([(u, top - .055, shut - .075, top + .14*h - .055, .00255),
                      (u*1.061, top + thick - .055, shut + thick - .075,
                       top + .14*h + thick - .055, .00255)])
        lower.append([(u*1.024, bottom - .013, shut - .055, bottom - .105*h - .013, .00224),
                      (u, bottom + .021, shut + .048, bottom - .105*h + .021, .00224)])
    for i in range(6):
        strip([[tuple(a + (b-a)*j/6 for a,b in zip(lo,hi)) for j in (i, i+1)]
               for lo,hi in white], 0)
    strip(upper, 1)
    strip(lower, 1)
    if who != "ayah":
        # Outer lash rotates down with the upper lid.
        strip([[(.78, .62, .045, .71, .0027), (.81, .747, .19, .84, .0027)],
               [(.988, .71, .118, .8, .0027), (.959, .816, .21, .91, .0027)],
               [(1.098, .946, .32, 1.04, .0027), (1.066, .96, .345, 1.05, .0027)]], 1)

    if who == "nara":
        # Two small cheek marks just outside the eye, under the outer lash.
        for u in (.785, .93):
            strip([[(u+.037, -.74, -.69, -.76, .0016), (u, -.558, -.511, -.58, .0016)],
                   [(u+.094, -.726, -.676, -.746, .0016), (u+.06, -.55, -.503, -.572, .0016)]], 2)

    mesh = bpy.data.meshes.new(f"Mata {who}.{side}")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.materials.append(face.data.materials[0])
    if who == "nara":
        mesh.materials.append(face.data.materials[2])
    for poly, idx in zip(mesh.polygons, slots):
        poly.material_index = idx
        poly.use_smooth = True
    eye = bpy.data.objects.new(mesh.name, mesh)
    face.users_collection[0].objects.link(eye)
    eye.parent = arm
    eye.parent_type = "BONE"
    eye.parent_bone = "head"
    bone = arm.data.bones["head"]
    eye.matrix_parent_inverse = (Matrix.Translation((0, -bone.length, 0))
                                 @ bone.matrix_local.inverted() @ face.matrix_local)
    eye.location = (sign * cx, 0, cz)
    eye.scale = (rx, 1, rz)
    eye.shape_key_add(name="Basis")
    lid = eye.shape_key_add(name="Kelopak")
    alert = eye.shape_key_add(name="Kaget")
    for key, positions in [(lid, closed), (alert, wide)]:
        for p, co in zip(key.data, positions):
            p.co = co
    drive(lid, arm, "min(1,max(1.32*b,0.43*h+2.4*max(0,l-0.31)+0.24*t))",
          b="Blink."+side, h="HappyEyes."+side, l="Tertawa", t="Lelah")
    drive(alert, arm, "s*max(0,1-1.32*b)", s="Kaget", b="Blink."+side)


def install_eyes(arms):
    for who, arm in arms.items():
        face = next(o for o in arm.children if o.name.startswith("Expressions"))
        skin = next(o for o in arm.children if o.name.startswith("Face"))
        # Mask only the two old dots and highlights; preserve the authored
        # eyebrows, visemes, all original shape keys and their drivers.
        if len(face.data.vertices) != 88:
            raise ValueError(f"Unexpected expression topology on {arm.name}")
        old = face.vertex_groups.new(name="Mata lama")
        old.add([*range(24), *range(30, 54)], 1, "REPLACE")
        mask = face.modifiers.new("Ganti mata", "MASK")
        mask.vertex_group = old.name
        mask.invert_vertex_group = True
        matrix = face.matrix_local.inverted() @ skin.matrix_local
        surface = BVHTree.FromPolygons([matrix @ v.co for v in skin.data.vertices],
                                       [p.vertices[:] for p in skin.data.polygons])
        mat = eye_material(who, arm)
        for side in ("L", "R"):
            build_eye(who, arm, face, surface, mat, side)
