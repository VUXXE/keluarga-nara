"""Keluarga Nara — B Teras + Jalan Kampung (~11 ep): lentera kertas menyala, pagar/gerbang, tiang listrik; redress Bu Ratna & Dimas = collection REDRESS_* (hidden, toggle di outliner).

Run: blender --background --python build_porch-street.py
Output: porch-street.blend + preview-porch-street.png (9:16)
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


# exterior: facade at y=2.2, street foreground y<-1.6
# dusk sky backdrop bands + moon + stars
box("sky", (0, 7.5, 4.2), (16, 0.1, 5.5), M("sky0", (0.32,0.30,0.44), 0.35), bevel=0)
box("sky_glow", (0, 7.45, 1.9), (16, 0.1, 1.1), M("skyglow", (0.92,0.55,0.30), 0.4), bevel=0)
cyl("moon", (2.6, 7.3, 4.7), 0.32, 0.05, M("moon", (0.98,0.92,0.75), 0.9), coll=HERO, sides=16, rot=(math.pi/2,0,0))
cyl("moon_cut", (2.78, 7.25, 4.82), 0.28, 0.05, M("sky0", (0.20,0.22,0.38), 0.35), coll=HERO, sides=16, rot=(math.pi/2,0,0))
for i in range(14):
    star(f"sky_star_{i}", (-4.5+i*0.68, 7.35, 4.3+(i%4)*0.35), 0.05, M("star_glow", (1.0,0.9,0.6), 1.2), coll=DRESS)
# ground: yard, sidewalk, street, ditch
box("yard", (0, 1.1, -0.03), (9, 2.4, 0.06), M("grass", (0.36,0.48,0.30)), bevel=0)
box("path", (-0.5, 0.55, 0.005), (1.1, 2.2, 0.03), M("paving", (0.72,0.64,0.52)), bevel=0)
box("sidewalk", (0, -0.55, 0.0), (9, 0.7, 0.08), M("paving", (0.72,0.64,0.52)), bevel=0)
box("ditch", (0, -1.05, -0.02), (9, 0.3, 0.05), M("ditch", (0.30,0.34,0.30)), bevel=0)
box("street", (0, -2.3, -0.04), (9, 2.2, 0.06), M("asphalt", (0.32,0.30,0.30)), bevel=0)
for i in range(6):
    box(f"street_line_{i}", (-3.5+i*1.4, -2.3, 0.0), (0.6, 0.09, 0.015), M("linen", LINEN), coll=DRESS, bevel=0)
# house facade + gable roof
box("facade", (0, 2.35, 1.45), (5.2, 0.25, 2.9), M("cream", CREAM), bevel=0)
prism_roof("roof", (0, 2.55, 2.9), 5.7, 2.1, 0.95, M("roof", (0.55,0.32,0.22)))
box("roof_ridge", (0, 2.55, 3.86), (5.75, 0.18, 0.08), M("wood_d", WOOD_D), bevel=0)
# porch: slab, posts, slanted roof, bench
box("porch_slab", (-0.5, 1.55, 0.09), (3.6, 1.5, 0.18), M("paving", (0.72,0.64,0.52)), bevel=0)
for px_ in (-2.1, 1.1):
    cyl("porch_post", (px_, 0.95, 1.35), 0.07, 2.35, M("wood", WOOD), sides=8)
box("porch_roof", (-0.5, 1.45, 2.62), (3.9, 1.7, 0.09), M("roof", (0.55,0.32,0.22)), rot=(0.16,0,0))
box("bench_seat", (0.55, 1.95, 0.48), (1.3, 0.42, 0.08), M("wood_l", WOOD_L), coll=DRESS)
box("bench_back", (0.55, 2.16, 0.78), (1.3, 0.07, 0.34), M("wood_l", WOOD_L), coll=DRESS)
for ddx in (-0.55, 0.55):
    box("bench_leg", (0.55+ddx, 1.95, 0.22), (0.08,0.36,0.44), M("wood_d", WOOD_D), coll=DRESS)
# door + warm windows
add_door(-1.15, 2.20, TEAL_D, name="house_door")
for i, wx_ in enumerate((0.55, 1.85)):
    box(f"win_glow_{i}", (wx_, 2.20, 1.65), (0.85, 0.06, 1.05), M("winwarm", (1.0,0.75,0.42), 0.85), coll=DRESS, bevel=0)
    box(f"win_frame_{i}", (wx_, 2.16, 1.65), (0.95, 0.05, 0.08), M("wood_d", WOOD_D), coll=DRESS, bevel=0)
    box(f"win_frameb_{i}", (wx_, 2.16, 1.12), (0.95, 0.05, 0.08), M("wood_d", WOOD_D), coll=DRESS, bevel=0)
    box(f"win_mull_{i}", (wx_, 2.16, 1.65), (0.06, 0.05, 1.05), M("wood_d", WOOD_D), coll=DRESS, bevel=0)
# hanging paper lantern (hero, lit)
lx, ly, lz = -0.5, 1.05, 2.05
cyl("lantern_cord", (lx, ly, lz+0.38), 0.012, 0.45, M("dark", DARK), coll=HERO, sides=6)
ico("lantern_paper", (lx, ly, lz), 0.21, M("lantern", (1.0,0.78,0.42), 1.5), coll=HERO, scale=(1,1,1.15), subdiv=2)
for i, dz in enumerate((-0.13, 0.0, 0.13)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.20-(abs(dz)*0.35), minor_radius=0.012,
        major_segments=14, minor_segments=5, location=(lx, ly, lz+dz))
    rib = bpy.context.active_object; rib.name = f"lantern_rib_{i}"; finish(rib, M("terra", TERRA), HERO, 0.0)
cyl("lantern_cap_t", (lx, ly, lz+0.26), 0.09, 0.05, M("wood_d", WOOD_D), coll=HERO, sides=10)
cone("lantern_tassel", (lx, ly, lz-0.36), 0.05, 0.01, 0.2, M("red", RED), coll=HERO, sides=8)
star("lantern_star", (lx, ly-0.21, lz), 0.07, M("red", RED), coll=HERO)
plant(-2.0, 1.15, 0.18, 1.0); plant(1.35, 1.15, 0.18, 0.85); plant(2.25, 0.6, 0, 1.15)
# low fence + gate (sides only, center open)
for side in (-1, 1):
    for i in range(5):
        box("fence_post", (side*(1.15+i*0.55), -0.15, 0.42), (0.09, 0.06, 0.84), M("wood_l", WOOD_L), coll=DRESS, bevel=0)
    box("fence_rail", (side*2.25, -0.15, 0.62), (2.4, 0.05, 0.09), M("wood", WOOD), coll=DRESS, bevel=0)
    box("fence_rail2", (side*2.25, -0.15, 0.30), (2.4, 0.05, 0.09), M("wood", WOOD), coll=DRESS, bevel=0)
for i in range(4):
    box(f"gate_slat_{i}", (0.62+i*0.2, -0.38+i*0.13, 0.42), (0.09, 0.05, 0.8), M("teal", TEAL), coll=DRESS, bevel=0)
box("gate_rail", (0.92, -0.18, 0.62), (0.85, 0.05, 0.09), M("teal_d", TEAL_D), coll=DRESS, bevel=0, rot=(0,0,0.57))
# tree left + bushes
cyl("tree_trunk", (-3.45, 0.7, 1.1), 0.16, 2.2, M("wood_d", WOOD_D), sides=8)
tube("tree_branch", (-3.45,0.7,1.9), (-2.9,0.7,2.6), 0.07, M("wood_d", WOOD_D))
for i, (tx_, tz_, r_) in enumerate([(-3.45,3.0,0.8),(-2.9,2.75,0.55),(-4.0,2.7,0.5)]):
    ico(f"tree_top_{i}", (tx_, 0.7, tz_), r_, M("green" if i%2==0 else "sage_l", GREEN if i%2==0 else SAGE_L), scale=(1,0.8,0.9))
for i, bx_ in enumerate((-2.6, 2.9, 3.5)):
    ico(f"bush_{i}", (bx_, 0.25, 0.32), 0.36, M("sage_l", SAGE_L), coll=DRESS, scale=(1.2,0.8,0.8))
# power pole + sagging cables
cyl("pole", (3.15, -0.75, 2.2), 0.09, 4.4, M("wood_d", WOOD_D), sides=8)
box("pole_cross", (3.15, -0.75, 4.05), (1.1, 0.08, 0.1), M("wood_d", WOOD_D), bevel=0)
for i, dx in enumerate((-0.45, 0.0, 0.45)):
    tube(f"cable_l_{i}", (3.15+dx,-0.75,4.05), (0.6,-0.75,3.55), 0.014, M("dark", DARK), coll=DRESS)
    tube(f"cable_l2_{i}", (0.6,-0.75,3.55), (-3.6,-0.75,4.0), 0.014, M("dark", DARK), coll=DRESS)
    tube(f"cable_r_{i}", (3.15+dx,-0.75,4.05), (5.2,-0.75,3.9), 0.014, M("dark", DARK), coll=DRESS)
# neighbour houses backdrop
for i, (nx, col) in enumerate([(-4.3, SAGE_L), (4.4, LINEN)]):
    box(f"neighbour_{i}", (nx, 2.6, 1.25), (2.2, 0.3, 2.5), M(f"neigh{i}", col), bevel=0)
    prism_roof(f"neighbour_roof_{i}", (nx, 2.6, 2.5), 2.5, 1.0, 0.8, M("roof", (0.55,0.32,0.22)))
    box(f"neighbour_win_{i}", (nx, 2.42, 1.4), (0.6, 0.06, 0.8), M("winwarm", (1.0,0.75,0.42), 0.6), coll=DRESS, bevel=0)
# --- redress collections (toggle in outliner; hidden by default) ---
BR = collection("REDRESS_BU_RATNA")
box("br_facade_panel", (0, 2.18, 1.45), (5.2, 0.06, 2.9), M("br_sage", (0.62,0.68,0.58)), coll=BR, bevel=0)
box("br_single_lamp", (0.55, 2.12, 1.65), (0.85, 0.06, 1.05), M("winwarm", (1.0,0.75,0.42), 0.85), coll=BR, bevel=0)
add_chair("br_porch_chair", (0.55, 1.7), math.pi, M("wood_l", WOOD_L), coll=BR)
plant(1.9, 1.0, 0.18, 0.7, coll=BR)
DM = collection("REDRESS_DIMAS")
box("dm_facade_panel", (0, 2.18, 1.45), (5.2, 0.06, 2.9), M("dm_brick", (0.78,0.52,0.36)), coll=DM, bevel=0)
add_door(-0.5, 2.12, ORANGE, name="dm_door", coll=DM)
ico("dm_ball", (0.7, 0.7, 0.17), 0.17, M("mustard", MUSTARD), coll=DM)
box("dm_toy", (1.15, 0.55, 0.12), (0.35,0.2,0.24), M("rose", ROSE), coll=DM)
for c in (BR, DM):
    c.hide_viewport = True; c.hide_render = True
std_lights(key_loc=(-2.5,-1.0,3.2), key_energy=120, key_color=(1.0,0.62,0.38),
           fill_energy=70, point=(-0.5,1.0,2.05))
finish_scene("porch-street.blend", "preview-porch-street.png", (0.15,-5.5,2.15), (-0.15,1.6,1.55), lens=24,
             world_color=(0.22,0.18,0.24), world_strength=0.6)
