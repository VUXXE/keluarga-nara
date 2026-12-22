"""Keluarga Nara — build 6 ultra-low-poly rigged characters inside Blender.

Run: blender --background --python build_in_blender.py
Output: keluarga-nara.blend + preview-blender.png (next to this script)

Design follows design/rig-ready/ sheets: faceted ball head, segmented
primitive parts with joint gaps, flat colors, dot eyes, T-pose.
Each part is rigid-weighted (1.0) to one bone — no weight painting.
"""
import bpy, math, os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- materials ----------
_mats = {}
def mat(name, rgb):
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        lin = tuple(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in rgb)
        bsdf.inputs["Base Color"].default_value = (*lin, 1)
        bsdf.inputs["Roughness"].default_value = 0.92
        _mats[name] = m
    return _mats[name]

SKIN=(0.85,0.60,0.40); BLACK=(0.07,0.07,0.08); CREAM=(0.95,0.90,0.80)
TEAL=(0.05,0.55,0.59); YELLOW=(0.96,0.75,0.16); ROSE=(0.78,0.46,0.50)
NAVY=(0.12,0.20,0.37); BROWN=(0.52,0.33,0.18); LILAC=(0.71,0.61,0.82)
PURPLE=(0.28,0.20,0.44); GREY=(0.60,0.60,0.62); MUSTARD=(0.85,0.62,0.22)
SAGE=(0.38,0.50,0.44); ORANGE=(0.88,0.45,0.16); DENIM=(0.13,0.28,0.45)
RED=(0.78,0.16,0.14)

# ---------- mesh helpers ----------
def finish(obj, material, collection, bone, armature, bevel=0.006):
    obj.data.materials.append(material)
    for p in obj.data.polygons:
        p.use_smooth = False
    if bevel:
        mod = obj.modifiers.new("soft_edges", 'BEVEL')
        mod.width = bevel; mod.segments = 1
    vg = obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    am = obj.modifiers.new("rig", 'ARMATURE')
    am.object = armature
    collection.objects.link(obj)
    return obj

def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    return bpy.data.objects.new(name, me)

def tapered_box(name, c, size, taper_top=1.0, taper_bot=1.0):
    sx, sy, sz = size; cx, cy, cz = c; v = []
    for zz, t in ((-0.5, taper_bot), (0.5, taper_top)):
        for yy in (-0.5, 0.5):
            for xx in (-0.5, 0.5):
                v.append((cx+xx*sx*t, cy+yy*sy*t, cz+zz*sz))
    f = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    return mesh_obj(name, v, f)

def segment(name, p1, p2, thick1, thick2=None, sides=6):
    """Low-poly tapered limb segment between two points."""
    p1, p2 = Vector(p1), Vector(p2)
    axis = (p2-p1).normalized()
    ref = Vector((0,0,1)) if abs(axis.z) < 0.9 else Vector((0,1,0))
    side = axis.cross(ref).normalized(); fwd = side.cross(axis)
    v = []
    for p, t in ((p1, thick1/2), (p2, (thick2 or thick1)/2)):
        for i in range(sides):
            a = 2*math.pi*i/sides + math.pi/sides
            off = side*math.cos(a)*t + fwd*math.sin(a)*t
            v.append(tuple(p+off))
    f = []
    for i in range(sides):
        j = (i+1) % sides
        f.append((i, j, sides+j, sides+i))
    f.append(tuple(reversed(range(sides))))
    f.append(tuple(range(sides, 2*sides)))
    return mesh_obj(name, v, f)

def ico(name, c, r, scale=(1,1,1), subdiv=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=r, location=c)
    obj = bpy.context.active_object; obj.name = name
    obj.scale = scale
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(scale=True)
    return obj

def cone(name, c, r_bot, r_top, h, sides=9):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r_bot, radius2=r_top,
                                    depth=h, location=c, rotation=(0, 0, math.pi/sides))
    obj = bpy.context.active_object; obj.name = name
    obj.scale.y = 0.82
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(scale=True)
    return obj

def star(name, c, r, depth=0.018):
    pts = []
    for i in range(10):
        a = math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*0.46
        pts.append((c[0]+rr*math.cos(a), c[2]+rr*math.sin(a)))
    v = [(x, c[1]+depth/2, z) for x, z in pts] + [(x, c[1]-depth/2, z) for x, z in pts]
    f = [tuple(range(9, -1, -1)), tuple(range(10, 20))]
    for i in range(10):
        j = (i+1) % 10
        f.append((i, j, 10+j, 10+i))
    return mesh_obj(name, v, f)

def disc(name, c, r, depth=0.016, sides=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=depth,
                                        location=c, rotation=(math.pi/2, 0, 0))
    obj = bpy.context.active_object; obj.name = name
    return obj

def glasses(name, c, w=0.058, h=0.052, material=None):
    parts = []
    for s in (-1, 1):
        ex = c[0] + s*(w/2+0.014)
        parts += [
            tapered_box(name+"_t", (ex, c[1], c[2]+h/2), (w, 0.01, 0.009)),
            tapered_box(name+"_b", (ex, c[1], c[2]-h/2), (w, 0.01, 0.009)),
            tapered_box(name+"_l", (ex-w/2, c[1], c[2]), (0.009, 0.01, h)),
            tapered_box(name+"_r", (ex+w/2, c[1], c[2]), (0.009, 0.01, h)),
        ]
    parts.append(tapered_box(name+"_bridge", (c[0], c[1], c[2]+h/4), (0.032, 0.01, 0.009)))
    return parts

# ---------- armature ----------
def make_armature(name, ox, P, collection):
    arm_data = bpy.data.armatures.new(name+"_rig")
    arm = bpy.data.objects.new(name+"_rig", arm_data)
    collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(bname, head, tail, parent=None):
        b = arm_data.edit_bones.new(bname)
        b.head = (ox+head[0], head[1], head[2]); b.tail = (ox+tail[0], tail[1], tail[2])
        if parent: b.parent = arm_data.edit_bones[parent]
        return b
    hip, sho, neck = P['hip'], P['shoulder_z'], P['neck']
    bone("root", (0,0,0), (0,0,0.12))
    bone("hips", (0,0,hip-0.08), (0,0,hip+0.06), "root")
    bone("spine", (0,0,hip+0.06), (0,0,sho), "hips")
    bone("neck", (0,0,sho), (0,0,neck), "spine")
    bone("head", (0,0,neck), (0,0,neck+0.22), "neck")
    for s, sgn in (("L",1),("R",-1)):
        ax, ua, fa = P['arm_x'], P['arm_len']*0.52, P['arm_len']*0.48
        bone(f"shoulder.{s}", (sgn*ax*0.4,0,sho), (sgn*ax,0,sho), "spine")
        bone(f"upper_arm.{s}", (sgn*ax,0,sho), (sgn*(ax+ua),0,sho), f"shoulder.{s}")
        bone(f"forearm.{s}", (sgn*(ax+ua),0,sho), (sgn*(ax+ua+fa),0,sho), f"upper_arm.{s}")
        bone(f"hand.{s}", (sgn*(ax+ua+fa),0,sho), (sgn*(ax+ua+fa+0.09),0,sho), f"forearm.{s}")
        lx = P['leg_x']
        bone(f"thigh.{s}", (sgn*lx,0,hip), (sgn*lx,0,P['knee']), "hips")
        bone(f"shin.{s}", (sgn*lx,0,P['knee']), (sgn*lx,0,P['ankle']), f"thigh.{s}")
        bone(f"foot.{s}", (sgn*lx,0,P['ankle']), (sgn*lx,-0.14,P['ankle']*0.4), f"shin.{s}")
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm

# ---------- character builder ----------
def build(name, ox, P, dress):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    arm = make_armature(name, ox, P, coll)
    def add(obj, material, bone, bevel=0.006):
        # shift geometry to character offset
        for v in obj.data.vertices: v.co.x += ox
        return finish(obj, material, coll, bone, arm, bevel)
    def add_at(obj, material, bone, bevel=0.006):
        # object already placed via location (ico/cone/disc): bake location, then offset
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=True)
        return add(obj, material, bone, bevel)
    hip, sho, neck = P['hip'], P['shoulder_z'], P['neck']
    head_c = (0, -0.01, neck + P['head_r']*0.92)
    # head + hair/hijab
    add_at(ico(name+"_hair", (P.get('hair_dx',0), 0.035, head_c[2]+P.get('hair_dz',0.02)),
               P['head_r']*1.09, P.get('hair_scale',(1.02,1,1.06))), mat(name+"_hair", P['hair_color']), "head", 0)
    add_at(ico(name+"_head", head_c, P['head_r']), mat("skin", SKIN), "head", 0)
    if P.get('bun'):
        add_at(ico(name+"_bun", (0, 0.15, head_c[2]+0.13), 0.085), mat(name+"_hair", P['hair_color']), "head", 0)
    # face: dot eyes + mouth (front = -Y)
    fy = head_c[1] - P['head_r']*0.94
    for s in (-1,1):
        add(tapered_box(name+"_eye", (s*P['head_r']*0.36, fy, head_c[2]+P['head_r']*0.10),
                        (P['head_r']*0.14, 0.014, P['head_r']*0.18)), mat("black", BLACK), "head", 0.002)
    add(tapered_box(name+"_mouth", (0, fy, head_c[2]-P['head_r']*0.36),
                    (P['head_r']*0.32, 0.014, 0.013)), mat("black", BLACK), "head", 0.002)
    if P.get('glasses'):
        for g in glasses(name+"_glasses", (0, fy-0.012, head_c[2]+P['head_r']*0.12)):
            add(g, mat("black", BLACK), "head", 0.001)
    if P.get('star_clip'):
        add(star(name+"_clip", (-P['head_r']*0.78, -P['head_r']*0.55, head_c[2]+P['head_r']*0.55), 0.037),
            mat("yellow", YELLOW), "head", 0.002)
    # torso
    torso_h = sho - hip + 0.10
    torso = cone(name+"_torso", (0, 0, hip+torso_h/2-0.04),
                 P['torso_w']*0.52, P['torso_w']*0.60, torso_h, sides=8)
    torso.scale.y = P['torso_d']/P['torso_w']*1.18
    bpy.context.view_layer.objects.active = torso
    bpy.ops.object.transform_apply(scale=True)
    add_at(torso, mat(name+"_top", P['top_color']), "spine", 0.008)
    if P.get('hijab_drape'):
        add_at(cone(name+"_hijab_drape", (0, 0.01, neck-0.10), 0.255, 0.155, 0.34, sides=9),
               mat(name+"_top", P['top_color']), "spine", 0.008)
    if P.get('torso_star'):
        add(star(name+"_star", (0, -P['torso_d']/2-0.012, hip+torso_h*0.55), 0.058),
            mat("yellow", YELLOW), "spine", 0.002)
    if P.get('torso_disc'):
        add_at(disc(name+"_disc", (0, -P['torso_d']/2-0.01, hip+torso_h*0.55), 0.055),
               mat("cream", CREAM), "spine", 0.002)
    # arms (T-pose, segmented with gaps)
    for s, sgn in (("L",1),("R",-1)):
        ax, ua, fa = P['arm_x'], P['arm_len']*0.52, P['arm_len']*0.48
        sh = (sgn*(ax+0.015), 0, sho); el = (sgn*(ax+ua-0.015), 0, sho)
        wr = (sgn*(ax+ua+fa-0.01), 0, sho)
        add(segment(name+f"_upper_arm.{s}", sh, el, P['arm_t']*1.55, P['arm_t']*1.3),
            mat(name+"_top", P['top_color']), f"upper_arm.{s}", 0.008)
        add(segment(name+f"_forearm.{s}", (sgn*(ax+ua+0.015),0,sho), wr, P['arm_t'], P['arm_t']*0.85),
            mat("skin", SKIN), f"forearm.{s}", 0.008)
        add_at(ico(name+f"_hand.{s}", (sgn*(ax+ua+fa+0.045), 0, sho), P['arm_t']*0.62,
                   (1.15,0.75,0.95), subdiv=1), mat("skin", SKIN), f"hand.{s}", 0)
    if dress:
        add_at(cone(name+"_dress", (0, 0, hip/2+0.02), P['dress_r'], P['torso_w']*0.52, hip+0.06),
               mat(name+"_dress", P['dress_color']), "hips", 0.01)
        if P.get('apron'):
            add(tapered_box(name+"_apron", (0, -P['dress_r']*0.74, hip*0.55),
                            (0.21, 0.03, hip*0.62), taper_top=0.72, taper_bot=1.1),
                mat("cream", CREAM), "hips", 0.008)
        for s, sgn in (("L",1),("R",-1)):
            add(tapered_box(name+f"_foot.{s}", (sgn*P['leg_x'], -0.05, 0.04),
                            (0.105, 0.22, 0.08)), mat("cream", CREAM), f"foot.{s}", 0.014)
    else:
        if P.get('shorts'):
            add(tapered_box(name+"_shorts", (0, 0, hip-0.07), (P['torso_w']*0.92, P['torso_d']*0.95, 0.20),
                            taper_top=1.0, taper_bot=1.05), mat(name+"_pants", P['pants_color']), "hips", 0.012)
        for s, sgn in (("L",1),("R",-1)):
            lx = sgn*P['leg_x']
            thigh_top = hip-0.10 if P.get('shorts') else hip+0.02
            add(segment(name+f"_thigh.{s}", (lx,0,thigh_top), (lx,0,P['knee']+0.015),
                        P['leg_t']*1.35, P['leg_t']*1.12),
                mat("skin" if P.get('shorts') else name+"_pants",
                    SKIN if P.get('shorts') else P['pants_color']), f"thigh.{s}", 0.01)
            add(segment(name+f"_shin.{s}", (lx,0,P['knee']-0.015), (lx,0,P['ankle']+0.01),
                        P['leg_t']*1.08, P['leg_t']*0.88),
                mat("skin" if P.get('shorts') else name+"_pants",
                    SKIN if P.get('shorts') else P['pants_color']), f"shin.{s}", 0.01)
            add(tapered_box(name+f"_foot.{s}", (lx, -0.055, 0.045),
                            (P['leg_t']*1.12, 0.23, 0.09)),
                mat(name+"_shoe", P['shoe_color']), f"foot.{s}", 0.02)
    return coll

CHARS = [
    ("nara", -3.35, dict(hip=0.56, shoulder_z=0.80, neck=0.87, head_r=0.215,
        arm_x=0.175, arm_len=0.40, arm_t=0.082, leg_x=0.088, knee=0.32, ankle=0.10,
        leg_t=0.10, torso_w=0.31, torso_d=0.20, hair_color=BLACK, top_color=TEAL,
        pants_color=CREAM, shoe_color=TEAL, star_clip=True, torso_star=True), False),
    ("dimas", -2.05, dict(hip=0.72, shoulder_z=0.82, neck=0.89, head_r=0.21,
        arm_x=0.175, arm_len=0.40, arm_t=0.082, leg_x=0.09, knee=0.33, ankle=0.10,
        leg_t=0.10, torso_w=0.31, torso_d=0.20, hair_color=BLACK, top_color=ORANGE,
        pants_color=DENIM, shoe_color=RED, torso_disc=True, shorts=True,
        hair_scale=(1.05,1,0.78), hair_dz=0.075), False),
    ("ibu-sari", -0.68, dict(hip=0.94, shoulder_z=1.26, neck=1.32, head_r=0.185,
        arm_x=0.21, arm_len=0.52, arm_t=0.09, leg_x=0.10, knee=0.48, ankle=0.09,
        leg_t=0.11, torso_w=0.35, torso_d=0.22, hair_color=ROSE, top_color=ROSE,
        dress_color=ROSE, dress_r=0.315, apron=True, hijab_drape=True,
        hair_scale=(1.06,1.02,1.12), hair_dz=0.015), True),
    ("ayah-bimo", 0.72, dict(hip=0.90, shoulder_z=1.34, neck=1.42, head_r=0.195,
        arm_x=0.23, arm_len=0.72, arm_t=0.095, leg_x=0.115, knee=0.49, ankle=0.10,
        leg_t=0.115, torso_w=0.39, torso_d=0.23, hair_color=BLACK, top_color=NAVY,
        pants_color=BROWN, shoe_color=BROWN, glasses=True,
        hair_scale=(1.03,1,0.72), hair_dz=0.085), False),
    ("nenek-lastri", 2.08, dict(hip=0.86, shoulder_z=1.16, neck=1.22, head_r=0.18,
        arm_x=0.20, arm_len=0.48, arm_t=0.085, leg_x=0.10, knee=0.45, ankle=0.09,
        leg_t=0.11, torso_w=0.34, torso_d=0.21, hair_color=GREY, top_color=LILAC,
        dress_color=PURPLE, dress_r=0.30, glasses=True, bun=True), True),
    ("bu-ratna", 3.38, dict(hip=0.84, shoulder_z=1.14, neck=1.20, head_r=0.18,
        arm_x=0.20, arm_len=0.48, arm_t=0.085, leg_x=0.10, knee=0.44, ankle=0.09,
        leg_t=0.11, torso_w=0.34, torso_d=0.21, hair_color=GREY, top_color=MUSTARD,
        dress_color=SAGE, dress_r=0.30, bun=True), True),
]
for name, ox, P, dress in CHARS:
    build(name, ox, P, dress)

# ---------- scene: ground, light, camera, render ----------
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
ground = bpy.context.active_object; ground.name = "ground"
ground.data.materials.append(mat("ground", (0.10, 0.10, 0.12)))

bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
sun = bpy.context.active_object
sun.data.energy = 3.2; sun.rotation_euler = (math.radians(52), 0, math.radians(28))
bpy.ops.object.light_add(type='AREA', location=(-4, -5, 3))
fill = bpy.context.active_object
fill.data.energy = 260; fill.data.size = 5
fill.rotation_euler = (math.radians(68), 0, math.radians(-32))

world = bpy.data.worlds.new("world"); bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.035, 0.05, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

bpy.ops.object.camera_add(location=(0, -8.6, 1.5))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(86), 0, 0)
cam.data.lens = 42
bpy.context.scene.camera = cam

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.render.resolution_x = 1800; scene.render.resolution_y = 950
scene.render.filepath = os.path.join(OUT, "preview-blender.png")
scene.view_settings.view_transform = 'Standard'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "keluarga-nara.blend"))
bpy.ops.render.render(write_still=True)
for name, *_ in CHARS:
    arm = bpy.data.objects[name+"_rig"]
    meshes = [o for o in bpy.data.collections[name].objects if o.type == 'MESH']
    tris = sum(len(o.data.polygons) for o in meshes)
    print(f"{name}: {len(arm.data.bones)} bones, {len(meshes)} parts, {tris} faces")
print("saved keluarga-nara.blend + preview-blender.png")
