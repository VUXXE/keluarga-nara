"""Keluarga Nara — Master Set A1: Dapur + Ruang Makan (ultra-low-poly, Blender).

Run: blender --background --python build_kitchen.py
Output: dapur.blend + preview-dapur.png (next to this script)
Follows design/environments.md: 4.5 x 3.5 m room, 3 walls, camera side open,
giant calendar center-back, window left (sunset), fridge right, dining table
with 5 chairs (5th = Bu Ratna foreshadowing), celengan tabung hero prop.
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

# ---------- room shell: 4.5 wide (x) x 3.5 deep (y), back wall y=+1.75 ----------
# floor planks
for i in range(9):
    x = -2.0 + i*0.5
    box(f"floor_{i}", (x, 0, -0.025), (0.48, 3.5, 0.05),
        M("wood_l" if i % 2 else "wood", WOOD_L if i % 2 else WOOD), bevel=0)
# back + side walls (camera side open)
box("wall_back", (0, 1.80, 1.35), (4.5, 0.1, 2.7), M("cream", CREAM), bevel=0)
box("wall_left", (-2.30, 0, 1.35), (0.1, 3.5, 2.7), M("cream2", (0.92,0.86,0.74)), bevel=0)
box("wall_right", (2.30, 0, 1.35), (0.1, 3.5, 2.7), M("cream2", (0.92,0.86,0.74)), bevel=0)
# teal wainscot strip on back wall
box("wainscot", (0, 1.74, 0.35), (4.5, 0.03, 0.7), M("teal_d", TEAL_D), bevel=0)
box("wainscot_trim", (0, 1.73, 0.72), (4.5, 0.04, 0.05), M("wood_d", WOOD_D), bevel=0)
# rug under table
box("rug", (0.1, -0.45, 0.012), (2.5, 1.9, 0.024), M("rose", ROSE), coll=DRESS, bevel=0)
box("rug_inner", (0.1, -0.45, 0.026), (2.2, 1.6, 0.01), M("jute", (0.76,0.64,0.45)), coll=DRESS, bevel=0)

# ---------- window (left, sunset) ----------
wx, wz = -1.45, 1.72
for _n,_c,_s in [("win_frame_t",(wx,1.73,wz+0.64),(1.05,0.07,0.09)),
                 ("win_frame_b",(wx,1.73,wz-0.64),(1.05,0.07,0.09)),
                 ("win_frame_l",(wx-0.49,1.73,wz),(0.09,0.07,1.35)),
                 ("win_frame_r",(wx+0.49,1.73,wz),(0.09,0.07,1.35))]:
    box(_n, _c, _s, M("teal", TEAL))
# sunset sky bands (emissive)
box("sky_top", (wx, 1.755, wz+0.42), (0.92, 0.02, 0.42), M("sky", SKY_TOP, 0.30), bevel=0)
box("sky_mid", (wx, 1.755, wz+0.02), (0.92, 0.02, 0.40), M("sunset", SUNSET, 0.45), bevel=0)
box("sky_low", (wx, 1.755, wz-0.40), (0.92, 0.02, 0.44), M("orange", ORANGE, 0.38), bevel=0)
cyl("sun_disc", (wx-0.18, 1.74, wz-0.08), 0.16, 0.02, M("sun", (1.0,0.80,0.35), 0.8),
    sides=12, rot=(math.pi/2, 0, 0))
# distant rooftops silhouette
box("roof1", (wx-0.28, 1.735, wz-0.52), (0.55, 0.02, 0.22), M("silh", TEAL_D), bevel=0)
box("roof2", (wx+0.30, 1.735, wz-0.56), (0.45, 0.02, 0.14), M("silh", TEAL_D), bevel=0)
# mullions + sill + curtains
box("win_mull_v", (wx, 1.715, wz), (0.05, 0.03, 1.24), M("teal", TEAL), bevel=0)
box("win_mull_h", (wx, 1.715, wz), (0.94, 0.03, 0.05), M("teal", TEAL), bevel=0)
box("win_sill", (wx, 1.68, wz-0.70), (1.18, 0.14, 0.06), M("wood", WOOD))
for s, sx in (("l", -0.60), ("r", 0.60)):
    box(f"curtain_{s}", (wx+sx, 1.70, wz+0.08), (0.20, 0.05, 1.30), M("linen", (0.88,0.78,0.62)))
box("curtain_rod", (wx, 1.69, wz+0.78), (1.45, 0.04, 0.04), M("wood_d", WOOD_D))
# plant on sill
cyl("plant_pot", (wx+0.34, 1.66, wz-0.60), 0.07, 0.11, M("terra", TERRA), coll=DRESS, sides=8)
ico("plant", (wx+0.34, 1.66, wz-0.47), 0.10, M("green", GREEN), coll=DRESS, scale=(1,0.8,0.9))

# ---------- giant wall calendar (hero, center) ----------
cx, cz = 0.12, 1.68
box("calendar", (cx, 1.72, cz), (0.95, 0.04, 1.25), M("paper", PAPER), coll=HERO)
box("cal_header", (cx, 1.695, cz+0.48), (0.95, 0.02, 0.28), M("teal", TEAL), coll=HERO, bevel=0)
star("cal_header_star", (cx-0.32, 1.68, cz+0.48), 0.085, M("yellow", YELLOW))
for i in range(4):  # fake title bars in header
    box(f"cal_title_{i}", (cx-0.08+i*0.13, 1.68, cz+0.48), (0.09, 0.015, 0.07),
        M("paper", PAPER), coll=HERO, bevel=0)
# date grid 7 x 5
for r in range(5):
    for cidx in range(7):
        gx = cx - 0.36 + cidx*0.12
        gz = cz + 0.22 - r*0.155
        tone = (0.90,0.86,0.76) if (r*7+cidx) % 3 else (0.84,0.80,0.70)
        box(f"cal_cell_{r}_{cidx}", (gx, 1.695, gz), (0.095, 0.012, 0.125),
            M(f"cell{tone[0]}", tone), coll=HERO, bevel=0)
# red circle around Ramadan date (row 4, col 1) + first gold star sticker
bpy.ops.mesh.primitive_torus_add(major_radius=0.072, minor_radius=0.013,
    major_segments=14, minor_segments=5,
    location=(cx-0.24, 1.685, cz-0.40), rotation=(math.pi/2,0,0))
ring = bpy.context.active_object; ring.name = "cal_red_circle"
finish(ring, M("red", RED), HERO, 0.0)
star("cal_star_1", (cx-0.36, 1.68, cz+0.22), 0.045, M("yellow", YELLOW))
box("cal_hanger", (cx, 1.72, cz+0.68), (0.30, 0.03, 0.05), M("wood_d", WOOD_D), coll=HERO)
# stool Nara stands on to circle the calendar
box("stool_top", (cx-0.05, 1.28, 0.34), (0.42, 0.34, 0.06), M("wood_l", WOOD_L), coll=DRESS)
for dx in (-0.16, 0.16):
    for dy in (-0.11, 0.11):
        box("stool_leg", (cx-0.05+dx, 1.28+dy, 0.16), (0.06, 0.06, 0.32),
            M("wood", WOOD), coll=DRESS)

# ---------- wall clock (hands settable per episode) ----------
kx, kz = -0.62, 2.38
cyl("clock_rim", (kx, 1.72, kz), 0.19, 0.045, M("teal_d", TEAL_D), coll=HERO,
    sides=14, rot=(math.pi/2, 0, 0))
cyl("clock_face", (kx, 1.70, kz), 0.165, 0.02, M("paper", PAPER), coll=HERO,
    sides=14, rot=(math.pi/2, 0, 0))
box("clock_hour", (kx+0.035, 1.685, kz+0.02), (0.10, 0.012, 0.025), M("dark", DARK),
    coll=HERO, bevel=0, rot=(0, 0, -0.5))
box("clock_min", (kx-0.01, 1.685, kz+0.06), (0.025, 0.012, 0.14), M("dark", DARK),
    coll=HERO, bevel=0, rot=(0, 0, 0.25))
cyl("clock_pin", (kx, 1.68, kz), 0.02, 0.02, M("red", RED), coll=HERO,
    sides=8, rot=(math.pi/2, 0, 0))

# ---------- fridge (right, hero) ----------
fx = 1.78
box("fridge", (fx, 1.42, 0.85), (0.78, 0.62, 1.70), M("teal_l", TEAL_L), coll=HERO)
box("fridge_split", (fx, 1.10, 1.18), (0.80, 0.02, 0.03), M("teal_d", TEAL_D), coll=HERO, bevel=0)
box("fridge_handle_top", (fx-0.30, 1.08, 1.05), (0.04, 0.04, 0.34), M("grey", GREY), coll=HERO)
box("fridge_handle_bot", (fx-0.30, 1.08, 0.78), (0.04, 0.04, 0.30), M("grey", GREY), coll=HERO)
for i, (dx, dz, col) in enumerate([(-0.18,1.48,YELLOW),(0.05,1.55,ROSE),
                                   (0.22,1.40,TEAL),(-0.05,1.32,YELLOW)]):
    star(f"fridge_magnet_{i}", (fx+dx, 1.095, dz), 0.045, M(f"mag{i}", col))
box("fridge_note", (fx+0.14, 1.095, 0.92), (0.26, 0.015, 0.34), M("paper", PAPER),
    coll=HERO, bevel=0, rot=(0, 0, 0.06))
star("fridge_note_star", (fx+0.14, 1.08, 1.0), 0.05, M("yellow", YELLOW))
box("fridge_schedule", (fx-0.20, 1.095, 0.62), (0.22, 0.015, 0.28), M("cream", CREAM),
    coll=HERO, bevel=0, rot=(0, 0, -0.05))

# ---------- cooking counter along left wall ----------
box("counter", (-1.96, 0.55, 0.45), (0.58, 2.1, 0.90), M("teal_d", TEAL_D))
box("counter_top", (-1.96, 0.55, 0.93), (0.64, 2.16, 0.06), M("wood_l", WOOD_L))
for i in range(3):
    box(f"cabinet_{i}", (-1.665, -0.15+i*0.68, 0.48), (0.02, 0.56, 0.66),
        M("teal", TEAL), bevel=0)
    cyl(f"cab_knob_{i}", (-1.64, -0.15+i*0.68+0.18, 0.72), 0.022, 0.03,
        M("yellow", YELLOW), sides=8, rot=(0, math.pi/2, 0))
# stove + kolak pot
box("stove", (-1.96, 1.18, 0.98), (0.52, 0.62, 0.05), M("dark", DARK))
for dx, dy in ((-0.13,-0.15),(0.13,-0.15),(-0.13,0.15),(0.13,0.15)):
    cyl("burner", (-1.96+dx, 1.18+dy, 1.01), 0.085, 0.015, M("grey", GREY), sides=10)
cyl("pot", (-1.96, 1.30, 1.13), 0.17, 0.20, M("grey", GREY), coll=DRESS, sides=11)
cyl("pot_lid", (-1.96, 1.30, 1.25), 0.18, 0.035, M("dark", DARK), coll=DRESS, sides=11)
ico("pot_knob", (-1.96, 1.30, 1.30), 0.035, M("wood_d", WOOD_D), coll=DRESS)
# kettle + jars + dish rack on counter
cone("kettle", (-1.96, 0.72, 1.06), 0.11, 0.07, 0.18, M("teal_l", TEAL_L), coll=DRESS, sides=9)
for i, (yy, col) in enumerate([(0.28, YELLOW), (0.02, ROSE), (-0.24, TEAL_L)]):
    cyl(f"jar_{i}", (-2.05, yy, 1.07), 0.075, 0.20, M(f"jar{i}", col), coll=DRESS, sides=9)
    cyl(f"jar_lid_{i}", (-2.05, yy, 1.19), 0.082, 0.035, M("wood_d", WOOD_D), coll=DRESS, sides=9)
# wall shelf with plates above counter
box("shelf", (-2.08, 0.45, 1.78), (0.34, 1.7, 0.05), M("wood", WOOD))
for i in range(4):
    cyl(f"plate_{i}", (-2.08, -0.05+i*0.34, 1.94), 0.13, 0.025,
        M("paper", PAPER), coll=DRESS, sides=11, rot=(0, math.pi/2 - 0.18, 0))
for i in range(3):
    cyl(f"cup_{i}", (-2.08, 0.95+i*0.0, 1.86), 0.001, 0.001, M("paper", PAPER), coll=DRESS, sides=6)
    cyl(f"mug_{i}", (-2.08, 0.92+i*0.22, 1.86), 0.05, 0.11,
        M(f"mug{i}", [ROSE, YELLOW, TEAL][i]), coll=DRESS, sides=8)

# ---------- dining table + 5 chairs ----------
tx, ty = 0.12, -0.45
box("table_top", (tx, ty, 0.74), (1.75, 0.98, 0.07), M("wood", WOOD))
for dx in (-0.78, 0.78):
    for dy in (-0.40, 0.40):
        box("table_leg", (tx+dx, ty+dy, 0.36), (0.09, 0.09, 0.72), M("wood_d", WOOD_D))
box("table_runner", (tx, ty, 0.785), (1.55, 0.34, 0.015), M("rose", ROSE), coll=DRESS, bevel=0)

def chair(name, c, rotz, material):
    """Simple low-poly chair; local +y = back direction before rotz."""
    parts = []
    seat = box(name+"_seat", (0,0,0.45), (0.42,0.40,0.06), material, coll=DRESS)
    parts.append(seat)
    parts.append(box(name+"_back_top", (0,0.20,0.92), (0.42,0.06,0.20), material, coll=DRESS))
    parts.append(box(name+"_back_mid", (0,0.20,0.68), (0.42,0.06,0.14), material, coll=DRESS))
    for dx in (-0.18, 0.18):
        parts.append(box(name+"_back_post", (dx,0.20,0.72), (0.06,0.06,0.55),
                         material, coll=DRESS))
    for dx in (-0.17, 0.17):
        for dy in (-0.15, 0.15):
            parts.append(box(name+"_leg", (dx,dy,0.22), (0.06,0.06,0.45),
                             M("wood_d", WOOD_D), coll=DRESS))
    ca, sa = math.cos(rotz), math.sin(rotz)
    for o in parts:
        x, y, z = o.location
        o.location = (c[0] + x*ca - y*sa, c[1] + x*sa + y*ca, z)
        o.rotation_euler.z += rotz
    return parts

chair("chair_far_l", (tx-0.45, ty+0.78), 0, M("wood_l", WOOD_L))
chair("chair_far_r", (tx+0.48, ty+0.78), 0, M("wood_l", WOOD_L))
chair("chair_near_l", (tx-0.45, ty-0.78), math.pi, M("wood_l", WOOD_L))
chair("chair_near_r", (tx+0.48, ty-0.78), math.pi, M("wood_l", WOOD_L))
chair("chair_bu_ratna", (tx+1.18, ty), -math.pi/2, M("rose", ROSE))  # 5th chair

# ---------- celengan tabung (hero prop on table) ----------
px, py, pz = tx-0.42, ty+0.02, 0.78
cyl("celengan_tabung", (px, py, pz+0.14), 0.115, 0.28, M("sage", TEAL), coll=HERO, sides=12)
cyl("celengan_lid", (px, py, pz+0.29), 0.12, 0.03, M("wood_l", WOOD_L), coll=HERO, sides=12)
cyl("celengan_base", (px, py, pz+0.015), 0.12, 0.03, M("terra", TERRA), coll=HERO, sides=12)
box("celengan_slot", (px, py, pz+0.307), (0.11, 0.018, 0.012), M("dark", DARK), coll=HERO, bevel=0)
cyl("coin", (px, py, pz+0.35), 0.045, 0.012, M("yellow", YELLOW), coll=HERO, sides=12, rot=(math.pi/2, 0, 0.3))
star("celengan_star", (px, py-0.118, pz+0.15), 0.05, M("yellow", YELLOW), coll=HERO)
# dates plate + glasses on table
cyl("dates_plate", (tx+0.35, ty-0.12, 0.80), 0.17, 0.03, M("paper", PAPER), coll=DRESS, sides=12)
for i in range(7):
    a = i*2.4
    ico(f"date_{i}", (tx+0.35+0.08*math.cos(a), ty-0.12+0.08*math.sin(a), 0.845),
        0.038, M("brown_d", BROWN_D), coll=DRESS, scale=(1.3,0.8,0.8))
ico("date_top", (tx+0.35, ty-0.12, 0.88), 0.04, M("brown_d", BROWN_D), coll=DRESS, scale=(1.3,0.8,0.8))
for i, dx in enumerate((-0.05, 0.62)):
    cyl(f"glass_{i}", (tx+dx, ty+0.28, 0.85), 0.05, 0.14, M("teal_l", TEAL_L),
        coll=DRESS, sides=8)
cyl("teapot", (tx+0.68, ty-0.25, 0.86), 0.09, 0.15, M("rose", ROSE), coll=DRESS, sides=9)
ico("teapot_lid", (tx+0.68, ty-0.25, 0.95), 0.04, M("wood_d", WOOD_D), coll=DRESS)

# ---------- hanging lamp + broom corner + basket ----------
cyl("lamp_cord", (tx, ty, 2.58), 0.012, 0.28, M("dark", DARK), sides=6)
cone("lamp_shade", (tx, ty, 2.36), 0.26, 0.07, 0.22, M("rattan", (0.72,0.52,0.30)), sides=11)
ico("lamp_bulb", (tx, ty, 2.26), 0.055, M("bulb", (1.0,0.85,0.55), 2.2), subdiv=2)
cyl("broom_stick", (2.02, 0.55, 0.75), 0.02, 1.35, M("wood", WOOD), coll=DRESS,
    sides=6, rot=(0.16, 0, -0.10))
cone("broom_head", (2.10, 0.48, 0.16), 0.11, 0.035, 0.34, M("yellow", (0.85,0.70,0.35)),
     coll=DRESS, sides=8, rot=(0.16, 0, -0.10))
cyl("basket", (-1.55, -1.25, 0.20), 0.24, 0.40, M("wood_l", WOOD_L), coll=DRESS, sides=9)
for i in range(4):
    ico(f"basket_veg_{i}", (-1.55+0.10*math.cos(i*1.7), -1.25+0.10*math.sin(i*1.7), 0.44),
        0.075, M("green", GREEN), coll=DRESS)

# ---------- lights ----------
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.11, 0.08, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

def light(name, typ, loc, energy, color, rot=(0,0,0), size=1.0):
    ld = bpy.data.lights.new(name, typ)
    ld.energy = energy; ld.color = color
    if typ == 'AREA': ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size*1.3
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot
    scene.collection.objects.link(o)
    return o

# sunset key through window
light("sunset_key", 'AREA', (wx, 1.45, wz), 95, (1.0, 0.62, 0.34),
      rot=(math.radians(78), 0, math.radians(14)), size=1.1)
# warm pendant fill
light("lamp_light", 'POINT', (tx, ty, 2.18), 22, (1.0, 0.82, 0.58))
# soft camera-side fill so faces/props read on a phone
light("fill", 'AREA', (0.4, -3.6, 2.2), 110, (1.0, 0.88, 0.72),
      rot=(math.radians(72), 0, 0), size=2.6)

# ---------- camera 9:16 ----------
cam_data = bpy.data.cameras.new("Cam_9x16"); cam_data.lens = 27
cam = bpy.data.objects.new("Cam_9x16", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam.location = (0.18, -3.15, 1.72)
target = Vector((0.0, 0.9, 0.90))
cam.rotation_euler = (target - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()

scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.view_settings.view_transform = 'Standard'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "dapur.blend"))
scene.render.filepath = os.path.join(OUT, "preview-dapur.png")
bpy.ops.render.render(write_still=True)
tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print(f"DAPUR DONE objects={len(bpy.data.objects)} faces={tris}")
