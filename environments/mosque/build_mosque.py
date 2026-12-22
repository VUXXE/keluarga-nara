"""Keluarga Nara — E Masjid (Ep.26, 27, 47): eksterior kubah sage + menara; interior sudut bedug di collection MOSQUE_INTERIOR (x=+9).

Run: blender --background --python build_mosque.py
Output: mosque.blend + preview-mosque.png (9:16)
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


# exterior at origin, interior bedug corner offset x=+9 (collections)
EXT = collection("MOSQUE_EXTERIOR"); INT = collection("MOSQUE_INTERIOR")
box("sky", (0, 8.0, 4.6), (18, 0.1, 6.0), M("sky0", (0.30,0.28,0.44), 0.35), coll=EXT, bevel=0)
box("sky_glow", (0, 7.95, 1.9), (18, 0.1, 1.2), M("skyglow", (0.94,0.58,0.32), 0.35), coll=EXT, bevel=0)
cyl("moon", (3.1, 7.8, 5.1), 0.34, 0.05, M("moon", (0.98,0.92,0.75), 0.9), coll=HERO, sides=16, rot=(math.pi/2,0,0))
cyl("moon_cut", (3.3, 7.75, 5.24), 0.30, 0.05, M("sky0", (0.30,0.28,0.44), 0.35), coll=HERO, sides=16, rot=(math.pi/2,0,0))
box("courtyard", (0, -0.6, -0.03), (10, 6.5, 0.06), M("paving", (0.74,0.66,0.54)), coll=EXT, bevel=0)
box("path", (0, -1.2, 0.005), (1.6, 3.4, 0.03), M("jute", JUTE), coll=EXT, bevel=0)
# main building cream + sage dome (hero)
box("mosque_body", (-0.4, 2.3, 1.5), (4.4, 0.4, 3.0), M("cream", CREAM), coll=EXT, bevel=0)
box("mosque_trim", (-0.4, 2.05, 3.02), (4.6, 0.5, 0.16), M("teal", TEAL), coll=EXT, bevel=0)
cyl("dome_drum", (-0.4, 2.3, 3.28), 1.02, 0.55, M("sage_l", SAGE_L), coll=EXT, sides=14)
ico("dome", (-0.4, 2.3, 3.82), 1.12, M("teal", TEAL), coll=HERO, scale=(1,1,0.88), subdiv=2)
cyl("dome_finial", (-0.4, 2.3, 4.85), 0.035, 0.4, M("yellow", YELLOW), coll=HERO, sides=7)
cyl("dome_crescent", (-0.4, 2.28, 5.18), 0.16, 0.04, M("yellow", YELLOW), coll=HERO, sides=14, rot=(math.pi/2,0,0))
cyl("dome_crescent_cut", (-0.31, 2.24, 5.26), 0.14, 0.04, M("worldmatch", (0.40,0.36,0.48), 0.3), coll=HERO, sides=14, rot=(math.pi/2,0,0))
# arched door + windows glowing
arch_panel("mosque_door_frame", -0.4, 2.06, 0.35, 1.15, 2.15, M("wood_d", WOOD_D), coll=EXT)
arch_panel("mosque_door", -0.4, 2.02, 0.35, 0.95, 2.0, M("teal_d", TEAL_D), coll=EXT)
for i, wx_ in enumerate((-1.85, 1.05)):
    arch_panel(f"mosque_win_frame_{i}", wx_, 2.06, 0.9, 0.8, 1.7, M("wood_d", WOOD_D), coll=EXT)
    arch_panel(f"mosque_win_{i}", wx_, 2.02, 0.95, 0.64, 1.55, M("winwarm", (1.0,0.76,0.44), 0.85), coll=EXT)
# steps + sandals row
for i in range(3):
    box(f"step_{i}", (-0.4, 1.72-i*0.34, 0.26-i*0.11), (2.0, 0.36, 0.14), M("paving", (0.74,0.66,0.54)), coll=EXT, bevel=0)
sandal_cols = [ROSE, TEAL, MUSTARD, CLAY, SAGE_L]
for i in range(5):
    for s in (-1, 1):
        box(f"sandal_{i}_{s}", (-1.25+i*0.42+s*0.07, 0.72, 0.05), (0.11, 0.3, 0.045),
            M(f"sandal{i}", sandal_cols[i]), coll=DRESS, rot=(0,0,0.08*s))
# minaret right
cyl("minaret", (2.35, 2.3, 2.1), 0.42, 4.2, M("cream", CREAM), coll=EXT, sides=12)
cyl("minaret_balcony", (2.35, 2.3, 3.55), 0.58, 0.18, M("teal", TEAL), coll=EXT, sides=12)
cone("minaret_cap", (2.35, 2.3, 4.65), 0.55, 0.05, 1.05, M("teal", TEAL), coll=HERO, sides=12)
ico("minaret_finial", (2.35, 2.3, 5.25), 0.09, M("yellow", YELLOW), coll=HERO)
arch_panel("minaret_win", 2.35, 1.86, 2.5, 0.4, 0.85, M("winwarm", (1.0,0.76,0.44), 0.85), coll=EXT)
# hanging lanterns + tree + low fence
for i, lx_ in enumerate((-1.18, 0.38)):
    cyl(f"ext_lantern_cord_{i}", (lx_, 1.85, 2.75), 0.01, 0.35, M("dark", DARK), coll=DRESS, sides=5)
    ico(f"ext_lantern_{i}", (lx_, 1.85, 2.45), 0.15, M("lantern", (1.0,0.78,0.42), 1.5), coll=HERO, scale=(1,1,1.15), subdiv=2)
cyl("tree_trunk", (-3.2, 0.9, 1.1), 0.16, 2.2, M("wood_d", WOOD_D), coll=EXT, sides=8)
for i, (tx_, tz_, r_) in enumerate([(-3.2,3.0,0.95),(-2.55,2.75,0.62),(-3.8,2.7,0.58)]):
    ico(f"tree_top_{i}", (tx_, 0.9, tz_), r_, M("green" if i%2==0 else "sage_l", GREEN if i%2==0 else SAGE_L), coll=EXT, scale=(1,0.8,0.9))
for side in (-1, 1):
    box("fence", (side*2.9, -2.2, 0.26), (3.0, 0.08, 0.52), M("sage_l", SAGE_L), coll=EXT, bevel=0)
plant(1.7, 1.2, 0, 1.0, coll=EXT); plant(-2.5, 1.2, 0, 0.9, coll=EXT)
# ---------- interior bedug corner at x=+9 ----------
OX = 9.0
box("int_floor", (OX, 0, -0.025), (5.0, 4.0, 0.05), M("wood_l", WOOD_L), coll=INT, bevel=0)
box("int_wall_back", (OX, 2.05, 2.2), (5.0, 0.1, 4.4), M("cream", CREAM), coll=INT, bevel=0)
box("int_wall_left", (OX-2.55, 0, 2.2), (0.1, 4.0, 4.4), M("cream2", (0.92,0.86,0.74)), coll=INT, bevel=0)
box("int_wall_right", (OX+2.55, 0, 2.2), (0.1, 4.0, 4.4), M("cream2", (0.92,0.86,0.74)), coll=INT, bevel=0)
# prayer carpet rows striped
for i in range(4):
    box(f"saf_row_{i}", (OX-0.3, 1.25-i*0.72, 0.02), (3.6, 0.58, 0.035),
        M("teal" if i%2==0 else "sage_l", TEAL if i%2==0 else SAGE_L), coll=INT, bevel=0)
    box(f"saf_stripe_{i}", (OX-0.3, 1.25-i*0.72, 0.042), (3.6, 0.1, 0.01), M("jute", JUTE), coll=INT, bevel=0)
# big bedug hero left
bx_, by_, bz_ = OX-1.55, 0.9, 0.95
cyl("bedug_body", (bx_, by_, bz_), 0.52, 1.35, M("wood", WOOD), coll=HERO, sides=14, rot=(0, math.pi/2, 0))
for s in (-1, 1):
    cyl("bedug_skin", (bx_+s*0.69, by_, bz_), 0.50, 0.05, M("linen", LINEN), coll=HERO, sides=14, rot=(0, math.pi/2, 0))
    cyl("bedug_ring", (bx_+s*0.60, by_, bz_), 0.545, 0.07, M("wood_d", WOOD_D), coll=HERO, sides=14, rot=(0, math.pi/2, 0))
for ddx in (-0.5, 0.5):
    box("bedug_stand", (bx_+ddx, by_, 0.28), (0.12, 0.85, 0.56), M("wood_d", WOOD_D), coll=HERO)
box("bedug_beam", (bx_, by_, 0.12), (1.35, 0.7, 0.1), M("wood_d", WOOD_D), coll=HERO, bevel=0)
tube("bedug_stick", (bx_+0.85, by_-0.55, 0.75), (bx_+0.72, by_-0.1, 1.05), 0.03, M("wood_l", WOOD_L), coll=HERO)
ico("bedug_stick_head", (bx_+0.72, by_-0.08, 1.07), 0.07, M("rose", ROSE), coll=HERO)
# pillars + arched windows sunset + mimbar
for i, px_ in enumerate((OX+0.6, OX+1.9)):
    cyl(f"pillar_{i}", (px_, 1.15, 1.6), 0.14, 3.2, M("cream", CREAM), coll=INT, sides=10)
    cyl(f"pillar_cap_{i}", (px_, 1.15, 2.95), 0.2, 0.18, M("teal", TEAL), coll=INT, sides=10)
for i, wx_ in enumerate((OX-0.5, OX+1.25)):
    arch_panel(f"int_win_frame_{i}", wx_, 1.98, 1.15, 0.85, 1.8, M("wood_d", WOOD_D), coll=INT)
    arch_panel(f"int_win_{i}", wx_, 1.94, 1.2, 0.69, 1.65, M("winwarm", (1.0,0.72,0.40), 0.8), coll=INT)
for i in range(4):
    box(f"mimbar_step_{i}", (OX+1.95, 0.95-i*0.3, 0.18+i*0.32), (0.75, 0.32, 0.14), M("wood", WOOD), coll=INT, bevel=0)
box("mimbar_seat", (OX+1.95, 1.35, 1.55), (0.8, 0.6, 0.5), M("wood_l", WOOD_L), coll=INT)
cone("mimbar_canopy", (OX+1.95, 1.35, 2.55), 0.62, 0.06, 0.7, M("teal", TEAL), coll=INT, sides=10)
for ddx in (-0.35, 0.35):
    cyl("mimbar_post", (OX+1.95+ddx, 1.15, 2.0), 0.035, 1.1, M("wood_d", WOOD_D), coll=INT, sides=7)
pendant(OX-0.7, 0.2, 2.75)
std_lights(key_loc=(-2.8,-1.5,3.6), key_energy=130, key_color=(1.0,0.66,0.40),
           fill_energy=75, point=(-0.4,1.4,2.45))
light("int_key", 'AREA', (OX+0.5, 1.4, 2.2), 55, (1.0,0.72,0.45), rot=(math.radians(75),0,0), size=1.6)
light("int_fill", 'AREA', (OX+0.4, -3.6, 2.4), 100, (1.0,0.88,0.72), rot=(math.radians(72),0,0), size=2.8)
finish_scene("mosque.blend", "preview-mosque.png", (0.25,-5.2,2.0), (0.0,2.0,2.0), lens=23,
             world_color=(0.22,0.18,0.26), world_strength=0.6)
setup_camera((OX+0.15, -4.5, 2.0), (OX-0.25, 1.0, 1.0), lens=23)
scene.render.filepath = os.path.join(OUT, "preview-mosque-interior.png")
bpy.ops.render.render(write_still=True)
print("DONE mosque interior preview")
