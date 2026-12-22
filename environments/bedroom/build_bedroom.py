"""Keluarga Nara — A4 Kamar Nara (Ep.10, 38): kasur selimut bintang, jam alarm, meja belajar, poster bulan.

Run: blender --background --python build_bedroom.py
Output: bedroom.blend + preview-bedroom.png (9:16)
Warm natural palette per design/environments.md (no teal/pink).
"""
import bpy, math, os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- materials ----------
_mats = {}
def mat(name, rgb, emit=0.0):
    if name not in _mats:
        m = bpy.data.materials.new(name); m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        lin = tuple(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in rgb)
        bsdf.inputs["Base Color"].default_value = (*lin, 1)
        bsdf.inputs["Roughness"].default_value = 0.92
        if emit:
            bsdf.inputs["Emission Color"].default_value = (*lin, 1)
            bsdf.inputs["Emission Strength"].default_value = emit
        _mats[name] = m
    return _mats[name]

CREAM=(0.95,0.90,0.80); PAPER=(0.98,0.96,0.90); TEAL=(0.36,0.47,0.40)
TEAL_D=(0.30,0.36,0.30); TEAL_L=(0.82,0.83,0.72); WOOD=(0.52,0.33,0.18)
WOOD_L=(0.68,0.47,0.28); WOOD_D=(0.38,0.24,0.13); ROSE=(0.72,0.45,0.34)
YELLOW=(0.96,0.75,0.16); RED=(0.78,0.16,0.14); GREY=(0.55,0.55,0.58)
DARK=(0.16,0.15,0.17); TERRA=(0.78,0.42,0.24); ORANGE=(0.95,0.55,0.20)
SUNSET=(1.0,0.62,0.28); SKY_TOP=(0.45,0.38,0.42); WHITE=(0.97,0.97,0.96)
GREEN=(0.30,0.55,0.32); BROWN_D=(0.30,0.18,0.10)

# ---------- collections ----------
def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
SET = collection("SET_A1_DAPUR")
HERO = collection("PROP_HERO")
DRESS = collection("DRESSING")

def finish(obj, material, coll=SET, bevel=0.004):
    if material: obj.data.materials.append(material)
    for p in obj.data.polygons: p.use_smooth = False
    if bevel:
        mod = obj.modifiers.new("soft_edges", 'BEVEL')
        mod.width = bevel; mod.segments = 1
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj

def box(name, c, size, material, coll=SET, bevel=0.004, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.dimensions = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, material, coll, bevel)

def cyl(name, c, r, h, material, coll=SET, sides=10, rot=(0,0,0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=h,
                                        location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name
    return finish(o, material, coll, bevel)

def cone(name, c, r1, r2, h, material, coll=SET, sides=9, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r1, radius2=r2,
                                    depth=h, location=c, rotation=rot)
    o = bpy.context.active_object; o.name = name
    return finish(o, material, coll, 0.0)

def ico(name, c, r, material, coll=SET, scale=(1,1,1), subdiv=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=r, location=c)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, material, coll, 0.0)

def star(name, c, r, material, coll=HERO, depth=0.014):
    pts = []
    for i in range(10):
        a = math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*0.46
        pts.append((c[0]+rr*math.cos(a), c[2]+rr*math.sin(a)))
    v = [(x, c[1]-depth/2, z) for x, z in pts] + [(x, c[1]+depth/2, z) for x, z in pts]
    f = [tuple(range(9, -1, -1)), tuple(range(10, 20))]
    for i in range(10):
        j = (i+1) % 10
        f.append((i, j, 10+j, 10+i))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me)
    return finish(o, material, coll, 0.0)

M = lambda n, c, e=0.0: mat(n, c, e)


# ---------- shared set helpers (warm natural palette, kitchen pattern) ----------
JUTE=(0.76,0.64,0.45); LINEN=(0.88,0.78,0.62); RATTAN=(0.72,0.52,0.30)
MUSTARD=(0.85,0.64,0.25); SAGE_L=(0.55,0.63,0.52); CLAY=(0.66,0.40,0.28)

def mat_alpha(name, rgb, alpha=0.35):
    if name not in _mats:
        m = bpy.data.materials.new(name); m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        lin = tuple(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in rgb)
        bsdf.inputs["Base Color"].default_value = (*lin, 1)
        bsdf.inputs["Alpha"].default_value = alpha
        bsdf.inputs["Roughness"].default_value = 0.15
        _mats[name] = m
    return _mats[name]

def room(w=4.5, d=3.5, h=2.7, wainscot=True):
    for i in range(int(w/0.5)):
        x = -w/2 + 0.25 + i*0.5
        box(f"floor_{i}", (x, 0, -0.025), (0.48, d, 0.05),
            M("wood_l" if i % 2 else "wood", WOOD_L if i % 2 else WOOD), bevel=0)
    box("wall_back", (0, d/2+0.05, h/2), (w, 0.1, h), M("cream", CREAM), bevel=0)
    box("wall_left", (-w/2-0.05, 0, h/2), (0.1, d, h), M("cream2", (0.92,0.86,0.74)), bevel=0)
    box("wall_right", (w/2+0.05, 0, h/2), (0.1, d, h), M("cream2", (0.92,0.86,0.74)), bevel=0)
    if wainscot:
        box("wainscot", (0, d/2-0.015, 0.35), (w, 0.03, 0.7), M("teal_d", TEAL_D), bevel=0)
        box("wainscot_trim", (0, d/2-0.025, 0.72), (w, 0.04, 0.05), M("wood_d", WOOD_D), bevel=0)

def star_flat(name, c, r, material, coll=DRESS, depth=0.012):
    pts = []
    for i in range(10):
        a = math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*0.46
        pts.append((c[0]+rr*math.cos(a), c[1]+rr*math.sin(a)))
    v = [(x, y, c[2]-depth/2) for x, y in pts] + [(x, y, c[2]+depth/2) for x, y in pts]
    f = [tuple(range(9, -1, -1)), tuple(range(10, 20))]
    for i in range(10):
        j = (i+1) % 10
        f.append((i, j, 10+j, 10+i))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me)
    return finish(o, material, coll, 0.0)

def tube(name, p1, p2, r, material, coll=SET, sides=6):
    a, b = Vector(p1), Vector(p2)
    mid = (a+b)/2; d = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=d.length, location=mid)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    return finish(o, material, coll, 0.0)

def prism_roof(name, c, w, d, h, material, coll=SET):
    x, y, z = c; hw, hd = w/2, d/2
    v = [(x-hw,y-hd,z),(x+hw,y-hd,z),(x+hw,y+hd,z),(x-hw,y+hd,z),
         (x-hw,y,z+h),(x+hw,y,z+h)]
    f = [(0,1,5,4),(3,2,5,4),(0,4,3),(1,2,5),(0,3,2,1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me)
    return finish(o, material, coll, 0.0)

def arch_panel(name, x, y, zbase, w, h, material, coll=SET, depth=0.06):
    box(name+"_body", (x, y, zbase+h/2-w/4), (w, depth, h-w/2), material, coll=coll, bevel=0)
    cyl(name+"_top", (x, y-0.012, zbase+h-w/2), w/2, depth, material, coll=coll,
        sides=12, rot=(math.pi/2, 0, 0))

def add_clock(x, z, y=1.72, r=0.19):
    cyl("clock_rim", (x, y, z), r, 0.045, M("teal_d", TEAL_D), coll=HERO, sides=14, rot=(math.pi/2,0,0))
    cyl("clock_face", (x, y-0.02, z), r*0.87, 0.02, M("paper", PAPER), coll=HERO, sides=14, rot=(math.pi/2,0,0))
    box("clock_hour", (x+r*0.18, y-0.035, z+r*0.1), (r*0.55, 0.012, 0.025), M("dark", DARK), coll=HERO, bevel=0, rot=(0,0,-0.5))
    box("clock_min", (x-r*0.05, y-0.035, z+r*0.32), (0.025, 0.012, r*0.75), M("dark", DARK), coll=HERO, bevel=0, rot=(0,0,0.25))
    cyl("clock_pin", (x, y-0.04, z), 0.02, 0.02, M("red", RED), coll=HERO, sides=8, rot=(math.pi/2,0,0))

def add_chair(name, c, rotz, material, coll=DRESS):
    parts = []
    parts.append(box(name+"_seat", (0,0,0.45), (0.42,0.40,0.06), material, coll=coll))
    parts.append(box(name+"_back_top", (0,0.20,0.92), (0.42,0.06,0.20), material, coll=coll))
    parts.append(box(name+"_back_mid", (0,0.20,0.68), (0.42,0.06,0.14), material, coll=coll))
    for dx in (-0.18, 0.18):
        parts.append(box(name+"_back_post", (dx,0.20,0.72), (0.06,0.06,0.55), material, coll=coll))
    for dx in (-0.17, 0.17):
        for dy in (-0.15, 0.15):
            parts.append(box(name+"_leg", (dx,dy,0.22), (0.06,0.06,0.45), M("wood_d", WOOD_D), coll=coll))
    ca, sa = math.cos(rotz), math.sin(rotz)
    for o in parts:
        x, y, z = o.location
        o.location = (c[0] + x*ca - y*sa, c[1] + x*sa + y*ca, z)
        o.rotation_euler.z += rotz
    return parts

def add_door(x, y, color, name="door", coll=SET, knob_side=1):
    box(name+"_frame", (x, y, 1.02), (0.95, 0.08, 2.08), M("wood_d", WOOD_D), coll=coll, bevel=0)
    box(name, (x, y-0.03, 1.0), (0.85, 0.05, 2.0), M(name+"_mat", color), coll=coll)
    box(name+"_panel_t", (x, y-0.065, 1.45), (0.6, 0.02, 0.8), M("wood", WOOD), coll=coll, bevel=0)
    box(name+"_panel_b", (x, y-0.065, 0.5), (0.6, 0.02, 0.65), M("wood", WOOD), coll=coll, bevel=0)
    ico(name+"_knob", (x+knob_side*0.32, y-0.09, 1.0), 0.035, M("yellow", YELLOW), coll=coll)

def add_window(x, z, y=1.73, w=1.0, h=1.3, sky=(SKY_TOP, SUNSET, ORANGE), emit=0.4, curtains=True):
    for _n,_c,_s in [("t",(x,y,z+h/2),(w+0.1,0.07,0.09)), ("b",(x,y,z-h/2),(w+0.1,0.07,0.09)),
                     ("l",(x-w/2,y,z),(0.09,0.07,h)), ("r",(x+w/2,y,z),(0.09,0.07,h))]:
        box("win_frame_"+_n, _c, _s, M("teal", TEAL))
    for i, col in enumerate(sky):
        box(f"sky_band_{i}", (x, y+0.025, z+h/2-(i+0.5)*h/3), (w-0.05, 0.02, h/3), M(f"sky{i}", col, emit), bevel=0)
    box("win_mull_v", (x, y-0.015, z), (0.05, 0.03, h-0.05), M("teal", TEAL), bevel=0)
    box("win_mull_h", (x, y-0.015, z), (w-0.05, 0.03, 0.05), M("teal", TEAL), bevel=0)
    box("win_sill", (x, y-0.05, z-h/2-0.05), (w+0.2, 0.14, 0.06), M("wood", WOOD))
    if curtains:
        for s, sx in (("l", -w/2-0.12), ("r", w/2+0.12)):
            box(f"curtain_{s}", (x+sx, y-0.03, z+0.05), (0.2, 0.05, h), M("linen", LINEN))
        box("curtain_rod", (x, y-0.04, z+h/2+0.14), (w+0.5, 0.04, 0.04), M("wood_d", WOOD_D))

def pendant(x, y, z=2.36):
    cyl("lamp_cord", (x, y, z+0.22), 0.012, 0.28, M("dark", DARK), sides=6)
    cone("lamp_shade", (x, y, z), 0.26, 0.07, 0.22, M("rattan", RATTAN), sides=11)
    ico("lamp_bulb", (x, y, z-0.10), 0.055, M("bulb", (1.0,0.85,0.55), 2.2), subdiv=2)

def plant(x, y, z=0.0, s=1.0, coll=DRESS):
    cyl("plant_pot", (x, y, z+0.14*s), 0.16*s, 0.28*s, M("terra", TERRA), coll=coll, sides=9)
    ico("plant_a", (x, y, z+0.45*s), 0.26*s, M("green", GREEN), coll=coll, scale=(1,0.85,0.9))
    ico("plant_b", (x+0.16*s, y, z+0.62*s), 0.18*s, M("sage_l", SAGE_L), coll=coll)
    ico("plant_c", (x-0.16*s, y, z+0.58*s), 0.15*s, M("green", GREEN), coll=coll)

def books(x, y, z, n=6, coll=DRESS, along="x"):
    cols = [ROSE, MUSTARD, TEAL, CLAY, SAGE_L, WOOD_L, RED]
    for i in range(n):
        h = 0.24 + (i % 3)*0.035
        if along == "x":
            box(f"book_{i}", (x+i*0.055, y, z+h/2), (0.045, 0.16, h), M(f"book{i%7}", cols[i%7]), coll=coll, bevel=0)
        else:
            box(f"book_{i}", (x, y+i*0.055, z+h/2), (0.16, 0.045, h), M(f"book{i%7}", cols[i%7]), coll=coll, bevel=0)

def light(name, typ, loc, energy, color, rot=(0,0,0), size=1.0):
    ld = bpy.data.lights.new(name, typ)
    ld.energy = energy; ld.color = color
    if typ == 'AREA': ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size*1.3
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot
    scene.collection.objects.link(o)
    return o

def std_lights(key_loc=( -1.2, 1.2, 1.8), key_energy=80, key_color=(1.0,0.7,0.45),
               fill_energy=100, fill_color=(1.0,0.88,0.72), point=None):
    light("key", 'AREA', key_loc, key_energy, key_color, rot=(math.radians(75),0,math.radians(10)), size=1.4)
    light("fill", 'AREA', (0.4, -3.8, 2.3), fill_energy, fill_color, rot=(math.radians(72),0,0), size=2.8)
    if point:
        light("warm_point", 'POINT', point, 18, (1.0,0.82,0.58))

_cam = None
def setup_camera(loc, target, lens=27):
    global _cam
    if _cam is None:
        cd = bpy.data.cameras.new("Cam_9x16"); cd.lens = lens
        _cam = bpy.data.objects.new("Cam_9x16", cd)
        scene.collection.objects.link(_cam); scene.camera = _cam
    _cam.data.lens = lens
    _cam.location = loc
    _cam.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()

def finish_scene(blend, preview, cam_loc, target, lens=27,
                 world_color=(0.16,0.11,0.08), world_strength=0.55):
    world = bpy.data.worlds.new("World"); scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*world_color, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = world_strength
    setup_camera(cam_loc, target, lens)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.view_settings.view_transform = 'Standard'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, blend))
    scene.render.filepath = os.path.join(OUT, preview)
    bpy.ops.render.render(write_still=True)
    faces = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print(f"DONE {blend} objects={len(bpy.data.objects)} faces={faces}")


room()
# bed left, headboard back wall, star blanket
bx, by = -1.15, 0.55
box("headboard", (bx, 1.62, 0.75), (1.25, 0.1, 1.3), M("wood", WOOD), coll=DRESS)
box("bed_frame", (bx, by, 0.28), (1.2, 2.1, 0.32), M("wood", WOOD), coll=DRESS)
box("mattress", (bx, by, 0.52), (1.12, 2.0, 0.18), M("paper", PAPER), coll=DRESS)
box("blanket", (bx, by-0.35, 0.63), (1.16, 1.3, 0.1), M("teal", TEAL), coll=HERO)
for i, (dx, dy) in enumerate([(-0.35,0.15),(0.3,-0.25),(-0.1,-0.75),(0.38,0.28),(-0.4,-0.55)]):
    star_flat(f"blanket_star_{i}", (bx+dx, by+dy, 0.69), 0.09, M("yellow", YELLOW), coll=HERO)
box("pillow", (bx, 1.28, 0.66), (0.75, 0.45, 0.16), M("linen", LINEN), coll=DRESS, rot=(0.15,0,0))
ico("plush", (bx+0.32, 1.15, 0.78), 0.13, M("rose", ROSE), coll=DRESS, scale=(1,0.8,1.1))
ico("plush_ear_l", (bx+0.22, 1.15, 0.92), 0.05, M("rose", ROSE), coll=DRESS)
ico("plush_ear_r", (bx+0.42, 1.15, 0.92), 0.05, M("rose", ROSE), coll=DRESS)
# rug
box("rug", (0.45, -0.55, 0.012), (1.9, 1.5, 0.024), M("jute", JUTE), coll=DRESS, bevel=0)
star_flat("rug_star", (0.45, -0.55, 0.03), 0.28, M("rose", ROSE), coll=DRESS)
# study desk right + lamp + alarm clock (Ep.10 04.30)
dx0, dy0 = 1.25, 1.05
box("desk_top", (dx0, dy0, 0.74), (1.3, 0.65, 0.06), M("wood_l", WOOD_L), coll=DRESS)
for ddx in (-0.58, 0.58):
    for ddy in (-0.26, 0.26):
        box("desk_leg", (dx0+ddx, dy0+ddy, 0.36), (0.07,0.07,0.72), M("wood_d", WOOD_D), coll=DRESS)
box("desk_drawer", (dx0+0.35, dy0, 0.58), (0.55, 0.55, 0.24), M("sage_l", SAGE_L), coll=DRESS)
add_chair("desk_chair", (dx0-0.1, dy0-0.62), math.pi, M("wood_l", WOOD_L))
# alarm clock hero
ax, ay, az = dx0-0.42, dy0+0.12, 0.92
cyl("alarm_body", (ax, ay, az), 0.13, 0.06, M("rose", ROSE), coll=HERO, sides=14, rot=(math.pi/2,0,0))
cyl("alarm_face", (ax, ay-0.035, az), 0.11, 0.02, M("paper", PAPER), coll=HERO, sides=14, rot=(math.pi/2,0,0))
box("alarm_hour", (ax+0.02, ay-0.05, az+0.01), (0.07,0.01,0.018), M("dark", DARK), coll=HERO, bevel=0, rot=(0,0,-0.9))
box("alarm_min", (ax-0.01, ay-0.05, az+0.04), (0.018,0.01,0.1), M("dark", DARK), coll=HERO, bevel=0, rot=(0,0,0.5))
for s in (-1, 1):
    ico("alarm_bell", (ax+s*0.1, ay, az+0.14), 0.045, M("yellow", YELLOW), coll=HERO, scale=(1,0.7,0.8))
    cyl("alarm_leg", (ax+s*0.08, ay, az-0.15), 0.015, 0.08, M("dark", DARK), coll=HERO, sides=6, rot=(0, s*0.3, 0))
# desk lamp lit
cyl("desklamp_base", (dx0+0.48, dy0+0.15, 0.80), 0.09, 0.05, M("teal_d", TEAL_D), coll=DRESS, sides=10)
tube("desklamp_arm", (dx0+0.48, dy0+0.15, 0.82), (dx0+0.30, dy0+0.05, 1.18), 0.02, M("teal_d", TEAL_D), coll=DRESS)
cone("desklamp_shade", (dx0+0.26, dy0+0.02, 1.22), 0.13, 0.05, 0.16, M("mustard", MUSTARD), coll=DRESS, sides=10, rot=(0.5,0,0.4))
ico("desklamp_bulb", (dx0+0.22, dy0-0.03, 1.16), 0.04, M("bulb", (1.0,0.85,0.55), 2.2), coll=DRESS, subdiv=2)
books(dx0-0.05, dy0+0.18, 0.77, n=4)
box("notebook", (dx0+0.05, dy0-0.12, 0.785), (0.34, 0.26, 0.02), M("paper", PAPER), coll=DRESS, bevel=0, rot=(0,0,-0.15))
# poster moon + stars center back
box("poster", (0.35, 1.73, 1.95), (0.85, 0.03, 1.1), M("night", (0.18,0.24,0.38)), coll=DRESS, bevel=0)
box("poster_frame", (0.35, 1.745, 1.95), (0.93, 0.02, 1.18), M("wood_d", WOOD_D), coll=DRESS, bevel=0)
cyl("poster_moon", (0.22, 1.70, 2.12), 0.17, 0.02, M("yellow", YELLOW), coll=DRESS, sides=14, rot=(math.pi/2,0,0))
cyl("poster_moon_cut", (0.32, 1.69, 2.18), 0.15, 0.02, M("night", (0.18,0.24,0.38)), coll=DRESS, sides=14, rot=(math.pi/2,0,0))
for i, (pxx, pzz) in enumerate([(0.62,2.3),(0.55,1.75),(0.12,1.62)]):
    star(f"poster_star_{i}", (pxx, 1.70, pzz), 0.06, M("yellow", YELLOW), coll=DRESS)
# door right back (hinged, Ep.38) + window left small dawn
add_door(1.95, 1.74, SAGE_L, name="bedroom_door", knob_side=-1)
add_window(-1.85, 2.05, w=0.7, h=0.85, sky=((0.35,0.42,0.58),(0.55,0.58,0.68),(0.85,0.72,0.55)), emit=0.3)
# toys foreground: car, ball, blocks
box("toy_car_body", (0.95, -0.85, 0.14), (0.5, 0.24, 0.16), M("rose", ROSE), coll=DRESS)
box("toy_car_cabin", (0.92, -0.85, 0.28), (0.26, 0.22, 0.14), M("mustard", MUSTARD), coll=DRESS)
for ddx in (-0.17, 0.17):
    for ddy in (-0.13, 0.13):
        cyl("toy_wheel", (0.95+ddx, -0.85+ddy, 0.07), 0.07, 0.04, M("dark", DARK), coll=DRESS, sides=10, rot=(math.pi/2,0,0))
ico("toy_ball", (-0.15, -1.05, 0.14), 0.14, M("mustard", MUSTARD), coll=DRESS)
for i, (bxx, byy, col) in enumerate([(1.55,-0.5,TEAL),(1.72,-0.48,ROSE),(1.63,-0.5,MUSTARD)]):
    box(f"toy_block_{i}", (bxx, byy, 0.09 if i<2 else 0.27), (0.17,0.17,0.17), M(f"block{i}", col), coll=DRESS, rot=(0,0,0.2*i))
pendant(0.3, -0.3, 2.45)
std_lights(key_loc=(-1.8,1.2,2.0), key_energy=26, key_color=(0.82,0.86,1.0),
           fill_energy=75, fill_color=(0.9,0.9,1.0), point=(1.45,0.95,1.15))
finish_scene("bedroom.blend", "preview-bedroom.png", (0.15,-3.35,1.8), (0.0,0.9,0.85),
             world_color=(0.10,0.13,0.20), world_strength=0.5)
