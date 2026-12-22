#!/usr/bin/env python3
"""Build ultra-low-poly rigged Keluarga Nara characters as .glb (glTF binary).

No dependencies beyond numpy. Each character: separated primitive parts,
15-bone skeleton, rigid 1.0 skin weights (no weight painting needed).
Import the .glb into Blender (File > Import > glTF) to get mesh + armature.
"""
import json, math, struct, os
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)))

# ---------- geometry helpers (return verts, tris in world/bind space) ----------
def box(cx, cy, cz, sx, sy, sz, taper_top=1.0, taper_bot=1.0):
    """Tapered box centered at c, size s. taper scales x/z at top/bottom."""
    v = []
    for yy, t in ((-0.5, taper_bot), (0.5, taper_top)):
        for zz in (-0.5, 0.5):
            for xx in (-0.5, 0.5):
                v.append((cx + xx * sx * t, cy + yy * sy, cz + zz * sz * t))
    # v: 0..3 bottom (z-,x- / z-,x+ / z+,x- / z+,x+), 4..7 top
    f = [(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),
         (2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
    return v, f

def box_between(p1, p2, thick, thick2=None):
    """Box segment from p1 to p2 (limbs in T-pose / vertical)."""
    p1, p2 = np.array(p1, float), np.array(p2, float)
    axis = p2 - p1; length = np.linalg.norm(axis); axis /= length
    up = np.array([0, 0, 1.0]) if abs(axis[2]) < 0.9 else np.array([0, 1.0, 0])
    side = np.cross(axis, up); side /= np.linalg.norm(side)
    fwd = np.cross(side, axis)
    t1 = thick / 2; t2 = (thick2 or thick) / 2
    v = []
    for p, t in ((p1, t1), (p2, t2)):
        for a, b in ((-1,-1),(1,-1),(-1,1),(1,1)):
            v.append(tuple(p + side * a * t + fwd * b * t))
    f = [(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),
         (2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
    return v, f

def icosphere(c, r, scale=(1,1,1)):
    t = (1 + math.sqrt(5)) / 2
    verts = [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),
             (0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    faces = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),
             (11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),
             (3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    # subdivide once -> 80 tris
    cache = {}
    def mid(a, b):
        k = tuple(sorted((a, b)))
        if k not in cache:
            m = tuple((np.array(verts[a]) + np.array(verts[b])) / 2)
            cache[k] = len(verts); verts.append(m)
        return cache[k]
    new = []
    for a, b, cc in faces:
        ab, bc, ca = mid(a,b), mid(b,cc), mid(cc,a)
        new += [(a,ab,ca),(b,bc,ab),(cc,ca,bc),(ab,bc,ca)]
    out = []
    for v in verts:
        v = np.array(v, float); v = v / np.linalg.norm(v) * r
        out.append((c[0] + v[0]*scale[0], c[1] + v[1]*scale[1], c[2] + v[2]*scale[2]))
    return out, new

def cone(cx, cy, cz, r_bot, r_top, h, seg=8):
    v, f = [], []
    for yy, r in ((cy - h/2, r_bot), (cy + h/2, r_top)):
        for i in range(seg):
            a = 2 * math.pi * i / seg + math.pi / seg
            v.append((cx + r * math.sin(a), yy, cz + r * math.cos(a) * 0.82))
    for i in range(seg):
        j = (i + 1) % seg
        f += [(i, j, seg + j), (i, seg + j, seg + i)]
    cb, ct = len(v), len(v) + 1
    v += [(cx, cy - h/2, cz), (cx, cy + h/2, cz)]
    for i in range(seg):
        j = (i + 1) % seg
        f += [(cb, j, i), (ct, seg + i, seg + j)]
    return v, f

def star(cx, cy, cz, r, depth=0.02):
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    v = [(x, y, cz - depth/2) for x, y in pts] + [(x, y, cz + depth/2) for x, y in pts]
    f = []
    for i in range(1, 9):
        f.append((10, 10 + i, 10 + i + 1))          # front fan
        f.append((0, i + 1, i))                      # back fan
    for i in range(10):
        j = (i + 1) % 10
        f += [(i, j, 10 + j), (i, 10 + j, 10 + i)]
    return v, f

def glasses(cx, cy, cz, w=0.055, h=0.05):
    parts = []
    for s in (-1, 1):
        ex = cx + s * (w/2 + 0.012)
        parts.append(box(ex, cy + h/2, cz, w, 0.008, 0.008))
        parts.append(box(ex, cy - h/2, cz, w, 0.008, 0.008))
        parts.append(box(ex - w/2, cy, cz, 0.008, h, 0.008))
        parts.append(box(ex + w/2, cy, cz, 0.008, h, 0.008))
    parts.append(box(cx, cy + h/4, cz, 0.03, 0.008, 0.008))
    return merge(parts)

def merge(parts):
    v, f = [], []
    for pv, pf in parts:
        off = len(v); v += pv
        f += [tuple(i + off for i in tri) for tri in pf]
    return v, f

# ---------- character definitions ----------
SKIN = (0.85, 0.62, 0.42); BLACK = (0.08, 0.08, 0.09); WHITE = (0.96, 0.94, 0.90)
TEAL = (0.08, 0.57, 0.61); CREAM = (0.95, 0.91, 0.82); YELLOW = (0.95, 0.76, 0.19)
ROSE = (0.79, 0.48, 0.52); NAVY = (0.14, 0.21, 0.37); BROWN = (0.54, 0.35, 0.20)
LILAC = (0.72, 0.62, 0.82); PURPLE = (0.29, 0.21, 0.44); GREY = (0.62, 0.62, 0.64)

BONES = ["root","hips","spine","neck","head",
         "shoulder.L","upper_arm.L","forearm.L","hand.L",
         "shoulder.R","upper_arm.R","forearm.R","hand.R",
         "thigh.L","shin.L","foot.L","thigh.R","shin.R","foot.R"]
PARENT = {"root":None,"hips":"root","spine":"hips","neck":"spine","head":"neck",
          "shoulder.L":"spine","upper_arm.L":"shoulder.L","forearm.L":"upper_arm.L","hand.L":"forearm.L",
          "shoulder.R":"spine","upper_arm.R":"shoulder.R","forearm.R":"upper_arm.R","hand.R":"forearm.R",
          "thigh.L":"hips","shin.L":"thigh.L","foot.L":"shin.L",
          "thigh.R":"hips","shin.R":"thigh.R","foot.R":"shin.R"}

def skeleton(h_hip, h_shoulder, h_neck, arm_x, arm_len, leg_x, h_knee, h_ankle):
    """World positions of bone pivots. T-pose arms along +/-X."""
    ua, fa = arm_len * 0.52, arm_len * 0.48
    return {
        "root": (0,0,0), "hips": (0,h_hip,0), "spine": (0,(h_hip+h_shoulder)/2,0),
        "neck": (0,h_neck,0), "head": (0,h_neck+0.03,0),
        "shoulder.L": (arm_x*0.55,h_shoulder,0), "upper_arm.L": (arm_x,h_shoulder,0),
        "forearm.L": (arm_x+ua,h_shoulder,0), "hand.L": (arm_x+ua+fa,h_shoulder,0),
        "shoulder.R": (-arm_x*0.55,h_shoulder,0), "upper_arm.R": (-arm_x,h_shoulder,0),
        "forearm.R": (-arm_x-ua,h_shoulder,0), "hand.R": (-arm_x-ua-fa,h_shoulder,0),
        "thigh.L": (leg_x,h_hip,0), "shin.L": (leg_x,h_knee,0), "foot.L": (leg_x,h_ankle,0),
        "thigh.R": (-leg_x,h_hip,0), "shin.R": (-leg_x,h_knee,0), "foot.R": (-leg_x,h_ankle,0),
    }

def arms(skel, thick, sleeve_color, skin_color=SKIN):
    parts = []
    for s in ("L","R"):
        sh, el, wr = skel[f"upper_arm.{s}"], skel[f"forearm.{s}"], skel[f"hand.{s}"]
        parts.append((box_between(sh, el, thick*1.25, thick), sleeve_color, f"upper_arm.{s}"))
        parts.append((box_between(el, wr, thick, thick*0.85), skin_color, f"forearm.{s}"))
        hx = wr[0] + (0.045 if s=="L" else -0.045)
        parts.append((box(hx, wr[1], 0, 0.09, thick*0.95, thick*0.7), skin_color, f"hand.{s}"))
    return parts

def legs(skel, thick, pants, shoe):
    parts = []
    for s in ("L","R"):
        hip, knee, ank = skel[f"thigh.{s}"], skel[f"shin.{s}"], skel[f"foot.{s}"]
        parts.append((box_between(hip, knee, thick*1.3, thick*1.1), pants, f"thigh.{s}"))
        parts.append((box_between(knee, ank, thick*1.05, thick*0.85), pants, f"shin.{s}"))
        parts.append((box(ank[0], ank[1]/2, 0.045, thick*1.05, ank[1], 0.20), shoe, f"foot.{s}"))
    return parts

def face(head_c, r, z_off=0.0):
    z = head_c[2] + r * 0.92 + z_off
    parts = []
    for s in (-1, 1):
        parts.append((box(head_c[0] + s*r*0.36, head_c[1] + r*0.08, z, r*0.13, r*0.16, 0.012), BLACK, "head"))
    parts.append((box(head_c[0], head_c[1] - r*0.34, z, r*0.30, 0.012, 0.012), BLACK, "head"))
    return parts

def build_nara():
    sk = skeleton(0.56, 0.80, 0.86, 0.17, 0.40, 0.085, 0.32, 0.09)
    head_c = (0, 1.02, 0.01)
    parts = [
        (icosphere((0,1.04,-0.035), 0.205, (1,1.05,1)), BLACK, "head"),          # hair chunk
        (icosphere(head_c, 0.19), SKIN, "head"),
        (star(-0.145, 1.13, 0.10, 0.035), YELLOW, "head"),                        # star clip
        (box(0, 0.68, 0, 0.30, 0.28, 0.19, taper_top=1.05, taper_bot=0.9), TEAL, "spine"),
        (star(0, 0.70, 0.105, 0.055), YELLOW, "spine"),
    ] + face(head_c, 0.19) + arms(sk, 0.075, TEAL) + legs(sk, 0.095, CREAM, TEAL)
    return sk, parts

def build_ibu():
    sk = skeleton(0.92, 1.24, 1.30, 0.20, 0.52, 0.10, 0.48, 0.08)
    head_c = (0, 1.44, 0.035)
    parts = [
        (icosphere((0,1.45,-0.03), 0.215, (1,1.08,1)), ROSE, "head"),             # hijab
        (icosphere(head_c, 0.165), SKIN, "head"),
        (box(0, 1.10, 0, 0.34, 0.30, 0.21, taper_top=1.0, taper_bot=0.92), ROSE, "spine"),
        (cone(0, 0.52, 0, 0.31, 0.175, 0.88), ROSE, "hips"),                      # dress cone
        (box(0, 0.78, 0.20, 0.24, 0.62, 0.03, taper_top=0.8, taper_bot=1.05), CREAM, "hips"),  # apron
    ] + face(head_c, 0.165) + arms(sk, 0.085, ROSE)
    for s in ("L","R"):
        ank = sk[f"foot.{s}"]
        parts.append((box(ank[0], 0.04, 0.05, 0.10, 0.08, 0.21), CREAM, f"foot.{s}"))
    return sk, parts

def build_ayah():
    sk = skeleton(0.88, 1.32, 1.40, 0.22, 0.58, 0.11, 0.48, 0.09)
    head_c = (0, 1.56, 0.01)
    parts = [
        (icosphere((0,1.63,-0.03), 0.185, (1,0.72,1)), BLACK, "head"),            # hair cap
        (icosphere(head_c, 0.175), SKIN, "head"),
        (glasses(0, 1.58, 0.175), BLACK, "head"),
        (box(0, 1.10, 0, 0.38, 0.48, 0.22, taper_top=1.06, taper_bot=0.9), NAVY, "spine"),
    ] + face(head_c, 0.175) + arms(sk, 0.09, NAVY) + legs(sk, 0.11, BROWN, BROWN)
    return sk, parts

def build_nenek():
    sk = skeleton(0.84, 1.14, 1.20, 0.19, 0.48, 0.10, 0.44, 0.08)
    head_c = (0, 1.34, 0.03)
    parts = [
        (icosphere((0,1.38,-0.035), 0.19, (1,0.95,1)), GREY, "head"),             # hair
        (icosphere((0,1.50,-0.13), 0.085), GREY, "head"),                         # bun
        (icosphere(head_c, 0.16), SKIN, "head"),
        (glasses(0, 1.36, 0.175, 0.05, 0.045), BROWN, "head"),
        (box(0, 1.00, 0, 0.33, 0.32, 0.20, taper_top=1.0, taper_bot=0.92), LILAC, "spine"),
        (cone(0, 0.46, 0, 0.29, 0.17, 0.80), PURPLE, "hips"),                     # sarong cone
    ] + face(head_c, 0.16) + arms(sk, 0.08, LILAC)
    for s in ("L","R"):
        ank = sk[f"foot.{s}"]
        parts.append((box(ank[0], 0.04, 0.05, 0.10, 0.08, 0.20), CREAM, f"foot.{s}"))
    return sk, parts

CHARACTERS = {"nara": build_nara, "ibu-sari": build_ibu,
              "ayah-bimo": build_ayah, "nenek-lastri": build_nenek}

# ---------- glTF writer ----------
def write_glb(name, skel, parts):
    bone_idx = {b: i for i, b in enumerate(BONES)}
    # group parts by color -> one primitive per material
    by_color = {}
    for (verts, tris), color, bone in parts:
        by_color.setdefault(color, []).append((verts, tris, bone))
    buffer = bytearray(); views = []; accessors = []
    def add_accessor(data, comp_type, acc_type, count, minmax=None):
        nonlocal buffer
        while len(buffer) % 4: buffer.append(0)
        off = len(buffer); buffer += data
        views.append({"buffer":0,"byteOffset":off,"byteLength":len(data)})
        acc = {"bufferView":len(views)-1,"componentType":comp_type,"count":count,"type":acc_type}
        if minmax: acc["min"], acc["max"] = minmax
        accessors.append(acc); return len(accessors)-1
    materials, primitives = [], []
    total_tris = 0
    for color, plist in by_color.items():
        pos, nor, joints, weights, idx = [], [], [], [], []
        for verts, tris, bone in plist:
            total_tris += len(tris)
            for tri in tris:
                a, b, c = (np.array(verts[i], float) for i in tri)
                n = np.cross(b-a, c-a); ln = np.linalg.norm(n)
                n = n/ln if ln else np.array([0,1,0.])
                for p in (a, b, c):
                    idx.append(len(pos)); pos.append(p); nor.append(n)
                    joints.append([bone_idx[bone],0,0,0]); weights.append([1,0,0,0])
        pos = np.array(pos, np.float32); nor = np.array(nor, np.float32)
        pa = add_accessor(pos.tobytes(), 5126, "VEC3", len(pos),
                          (pos.min(0).tolist(), pos.max(0).tolist()))
        na = add_accessor(nor.tobytes(), 5126, "VEC3", len(nor))
        ja = add_accessor(np.array(joints, np.uint8).tobytes(), 5121, "VEC4", len(joints))
        wa = add_accessor(np.array(weights, np.float32).tobytes(), 5126, "VEC4", len(weights))
        ia = add_accessor(np.array(idx, np.uint32).tobytes(), 5125, "SCALAR", len(idx))
        materials.append({"name":str(color),"pbrMetallicRoughness":
            {"baseColorFactor":[*color,1.0],"metallicFactor":0.0,"roughnessFactor":0.95},
            "doubleSided":True})
        primitives.append({"attributes":{"POSITION":pa,"NORMAL":na,"JOINTS_0":ja,"WEIGHTS_0":wa},
                           "indices":ia,"material":len(materials)-1})
    # inverse bind matrices (translation only)
    ibm = []
    for b in BONES:
        x, y, z = skel[b]
        ibm += [1,0,0,0, 0,1,0,0, 0,0,1,0, -x,-y,-z,1]
    ibm_acc = add_accessor(np.array(ibm, np.float32).tobytes(), 5126, "MAT4", len(BONES))
    # nodes: 0 = mesh, 1.. = bones
    nodes = [{"name":name,"mesh":0,"skin":0}]
    for b in BONES:
        p = PARENT[b]
        t = np.array(skel[b]) - (np.array(skel[p]) if p else 0)
        nodes.append({"name":b,"translation":t.tolist(),"children":[]})
    for i, b in enumerate(BONES):
        if PARENT[b]:
            nodes[1 + bone_idx[PARENT[b]]]["children"].append(1 + i)
    for n in nodes:
        if not n.get("children"): n.pop("children", None)
    gltf = {"asset":{"version":"2.0","generator":"keluarga-nara build_models.py"},
            "scene":0,"scenes":[{"nodes":[0,1]}],
            "nodes":nodes,"meshes":[{"name":name,"primitives":primitives}],
            "materials":materials,
            "skins":[{"name":"rig","joints":[1+i for i in range(len(BONES))],
                      "inverseBindMatrices":ibm_acc,"skeleton":1}],
            "accessors":accessors,"bufferViews":views,
            "buffers":[{"byteLength":len(buffer)}]}
    js = json.dumps(gltf).encode()
    while len(js) % 4: js += b" "
    while len(buffer) % 4: buffer.append(0)
    glb = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(buffer))
    glb += struct.pack("<II", len(js), 0x4E4F534A) + js
    glb += struct.pack("<II", len(buffer), 0x004E4942) + bytes(buffer)
    path = os.path.join(OUT, f"{name}.glb")
    open(path, "wb").write(glb)
    print(f"{name}.glb  {total_tris} tris  {len(BONES)} bones  {len(glb)//1024} KB")
    return path, total_tris

if __name__ == "__main__":
    for name, fn in CHARACTERS.items():
        skel, parts = fn()
        write_glb(name, skel, parts)
