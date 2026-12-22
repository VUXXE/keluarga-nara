"""
Keluarga Nara — Episode 1 SAMPLE animation (60s, 9:16, Eevee cinematic).

Starts from the approved keyframe scene (kitchen + cast rigs posed) and
adds full animation: camera moves, IK hand gestures, head turns, idle
sway, expression shape keys (emotion/blink/look/viseme lip-sync),
celengan tabung shake, gold star sticker placement.

VO timing (Gemini TTS 2-hit batch, see vo/): beats below are synced to
the measured line durations from silencedetect splits.

Run:
  blender -b --python build_ep1_sample.py            # build + save .blend
  EP1_RENDER=1 blender -b --python build_ep1_sample.py   # + render frames
Env: EP1_FPS (24), EP1_RES (720), EP1_START/EP1_END (frame range),
     EP1_FRAMES (output dir), EP1_STILL=<seconds> render one test frame.
"""
import bpy
import math
import os
import random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
KEYFRAME = os.path.expanduser(
    "~/workspace/proactivity/ramadan-ep1-keyframe/ep1-keyframe.blend")
FPS = int(os.environ.get("EP1_FPS", "24"))
DUR = 60.0

# ---------------------------------------------------------------- timeline
# VO line placement (seconds): (start, end, speaker)
VO = [
    (0.4, 6.6, "narrator"),    # 47 hari sebelum Ramadan...
    (7.0, 9.8, "nara"),        # Bu, kenapa sih semua orang nunggu Ramadan?
    (10.2, 13.4, "ibu"),       # Karena Ramadan itu tamu istimewa...
    (13.8, 16.7, "nara"),      # Rumah yang bersih?
    (17.1, 18.0, "ibu"),       # Dan hati yang bersih.
    (21.6, 24.7, "ayah"),      # Tahun ini Ayah janji. Tarawih, kita bareng terus.
    (25.1, 27.0, "nara"),      # Janji kelingking?
    (27.4, 28.4, "ayah"),      # Janji kelingking.
    (36.6, 39.0, "nara"),      # Aku juga mau siap-siap. (bisik)
    (45.0, 52.8, "narrator"),  # Waktu itu aku belum tahu...
]

# camera: (t, location, target)
CAM = [
    (0.0,  (-0.02, 0.45, 1.78), (-0.08, 1.68, 1.58)),   # calendar close-up
    (3.0,  (-0.02, 0.15, 1.75), (-0.05, 1.60, 1.50)),
    (6.5,  (0.04, -2.42, 1.72), (0.04, 0.70, 1.18)),    # family wide (keyframe)
    (9.5,  (-0.28, -1.80, 1.62), (-0.28, 0.75, 1.22)),  # push Ibu/Nara
    (16.5, (-0.20, -1.95, 1.65), (-0.15, 0.75, 1.20)),
    (19.5, (0.10, -2.30, 1.70), (0.10, 0.70, 1.18)),    # Ayah enters
    (22.5, (0.48, -1.78, 1.66), (0.48, 0.78, 1.24)),    # push Ayah/Nara
    (29.0, (0.05, -2.20, 1.68), (0.05, 0.65, 1.15)),    # wide
    (32.5, (-0.18, -1.45, 1.38), (-0.24, 0.10, 0.95)),  # celengan/table
    (36.5, (-0.15, -1.60, 1.45), (-0.15, 0.35, 1.05)),
    (40.0, (0.02, -1.55, 1.82), (0.00, 1.25, 1.62)),    # star placement
    (44.5, (0.00, -0.55, 1.85), (-0.10, 1.68, 1.68)),   # calendar close
    (52.0, (-0.04, 0.05, 1.82), (-0.12, 1.68, 1.66)),
    (60.0, (-0.06, 0.30, 1.80), (-0.12, 1.68, 1.64)),   # loop framing
]

# hand IK targets (armature space) per character/side: (t, xyz)
HANDS = {
    "nara": {
        "hand_IK.R": [
            (0, (-0.31, -0.04, 1.00)), (4.5, (-0.31, -0.04, 1.00)),  # point date
            (6.5, (-0.28, -0.22, 0.72)), (9.5, (-0.24, -0.28, 0.78)),
            (13.5, (-0.38, -0.20, 0.85)), (16.5, (-0.30, -0.24, 0.70)),  # shrug
            (20.5, (-0.24, -0.26, 0.74)),
            (25.0, (-0.02, -0.38, 0.98)), (28.6, (-0.02, -0.38, 0.98)),  # pinky up
            (30.5, (-0.22, -0.30, 0.58)), (36.0, (-0.22, -0.30, 0.58)),  # to celengan
            (39.5, (-0.36, -0.03, 1.06)), (42.5, (-0.36, -0.01, 1.06)),  # place star
            (45.0, (-0.30, -0.10, 0.95)), (60.0, (-0.30, -0.10, 0.95)),
        ],
        "hand_IK.L": [
            (0, (0.25, -0.08, 0.50)), (6.5, (0.24, -0.14, 0.55)),
            (13.5, (0.38, -0.20, 0.85)), (16.5, (0.26, -0.16, 0.58)),
            (25.0, (0.20, -0.24, 0.72)), (30.5, (0.24, -0.20, 0.55)),
            (39.5, (0.26, -0.10, 0.52)), (60.0, (0.26, -0.10, 0.52)),
        ],
    },
    "ibu": {
        "hand_IK.L": [
            (0, (0.30, -0.18, 0.95)), (7.0, (0.30, -0.18, 0.98)),
            (10.2, (0.36, -0.24, 1.20)), (11.5, (0.30, -0.28, 1.08)),
            (12.8, (0.38, -0.22, 1.22)), (13.6, (0.32, -0.20, 1.05)),
            (16.8, (0.34, -0.24, 1.14)), (18.2, (0.30, -0.20, 1.02)),
            (22.0, (0.28, -0.18, 0.95)), (32.0, (0.28, -0.18, 0.92)),
            (40.0, (0.32, -0.22, 1.08)), (45.0, (0.30, -0.20, 1.00)),
            (60.0, (0.30, -0.20, 1.00)),
        ],
        "hand_IK.R": [
            (0, (-0.20, -0.20, 0.76)), (10.2, (-0.26, -0.26, 0.92)),
            (13.6, (-0.20, -0.20, 0.78)), (25.0, (-0.18, -0.18, 0.74)),
            (40.0, (-0.24, -0.22, 0.86)), (60.0, (-0.20, -0.20, 0.78)),
        ],
    },
    "ayah": {
        "hand_IK.R": [
            (0, (-0.26, -0.14, 0.70)), (18.0, (-0.26, -0.14, 0.70)),
            (21.4, (-0.24, -0.34, 1.22)), (28.8, (-0.24, -0.34, 1.22)),  # pinky
            (30.5, (-0.26, -0.16, 0.72)), (40.0, (-0.28, -0.20, 0.85)),
            (45.0, (-0.26, -0.16, 0.75)), (60.0, (-0.26, -0.16, 0.75)),
        ],
        "hand_IK.L": [
            (0, (0.27, -0.12, 0.72)), (21.4, (0.27, -0.14, 0.74)),
            (28.8, (0.27, -0.14, 0.74)), (40.0, (0.28, -0.16, 0.78)),
            (60.0, (0.27, -0.12, 0.72)),
        ],
    },
}
POLES = {  # static elbow poles (from keyframe)
    "nara": {"elbow_pole.R": (-0.38, 0.28, 0.72), "elbow_pole.L": (0.34, 0.26, 0.55)},
    "ibu": {"elbow_pole.L": (0.42, 0.30, 0.72), "elbow_pole.R": (-0.40, 0.28, 0.78)},
    "ayah": {"elbow_pole.R": (-0.44, 0.30, 0.80), "elbow_pole.L": (0.44, 0.30, 0.85)},
}
# head euler (pitch, yaw, tilt): (t, xyz)
HEAD = {
    "nara": [
        (0, (-0.18, -0.12, 0.06)), (5.5, (-0.16, -0.10, 0.06)),   # calendar up
        (7.0, (0.02, 0.34, 0.10)), (13.4, (0.0, 0.32, 0.08)),    # to Ibu
        (16.8, (-0.04, 0.10, 0.14)), (20.0, (0.02, -0.34, 0.05)),  # to Ayah
        (28.8, (0.0, -0.30, 0.08)), (31.5, (0.34, -0.05, 0.05)),  # celengan down
        (38.5, (0.22, 0.05, 0.08)), (40.0, (-0.14, -0.08, 0.05)),  # calendar
        (45.0, (-0.12, -0.06, 0.06)), (60.0, (-0.12, -0.06, 0.06)),
    ],
    "ibu": [
        (0, (0.0, 0.14, -0.08)), (7.0, (0.04, 0.30, -0.08)),     # to Nara
        (13.6, (0.06, 0.28, -0.06)), (18.2, (0.02, 0.26, -0.08)),
        (21.0, (0.0, -0.05, -0.05)), (28.8, (0.02, 0.18, -0.08)),
        (36.0, (0.10, 0.22, -0.06)), (42.5, (-0.06, 0.24, -0.06)),
        (60.0, (-0.04, 0.20, -0.06)),
    ],
    "ayah": [
        (0, (0.08, -0.10, 0.05)), (18.0, (0.10, -0.05, 0.03)),   # tired enter
        (21.4, (0.04, -0.30, 0.05)), (28.8, (0.02, -0.30, 0.07)),  # to Nara
        (32.0, (0.14, -0.18, 0.04)), (42.5, (-0.05, -0.22, 0.05)),
        (60.0, (-0.03, -0.20, 0.05)),
    ],
}
# armature location tracks (Ayah enters; others stay) (t, xyz)
ARM_LOC = {
    "nara": [(0, (0.16, 1.26, 0.37)), (60, (0.16, 1.26, 0.37))],
    "ibu": [(0, (-0.74, 0.68, 0.0)), (60, (-0.74, 0.68, 0.0))],
    "ayah": [(0, (1.75, 0.85, 0.0)), (18.0, (1.75, 0.85, 0.0)),
             (21.2, (0.90, 0.78, 0.0)), (60, (0.90, 0.78, 0.0))],
}
# emotion shape-key tracks: (t, {key: value})
EMOTION = {
    "nara": [
        (0, {"Bingung": 0.55, "Senyum": 0.2}),
        (7.0, {"Bingung": 0.8, "Kaget": 0.25}),
        (10.2, {"Bingung": 0.45, "Senyum": 0.25}),
        (13.8, {"Kaget": 0.55, "Senyum": 0.4}),
        (17.1, {"Senyum": 0.85, "HappyEyes.L": 0.5, "HappyEyes.R": 0.5}),
        (21.6, {"Kaget": 0.5, "Senyum": 0.5}),
        (25.1, {"Senyum": 0.9, "Bangga": 0.4}),
        (28.4, {"Senyum": 1.0, "Tertawa": 0.35,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (32.0, {"Senyum": 0.35, "Bingung": 0.3}),
        (36.6, {"Senyum": 0.55, "Bangga": 0.5}),
        (40.0, {"Senyum": 0.8, "Bangga": 0.6}),
        (42.5, {"Senyum": 1.0, "Tertawa": 0.4, "Bangga": 0.7,
                "HappyEyes.L": 0.9, "HappyEyes.R": 0.9}),
        (60.0, {"Senyum": 0.9, "Bangga": 0.6,
                "HappyEyes.L": 0.6, "HappyEyes.R": 0.6}),
    ],
    "ibu": [
        (0, {"Senyum": 0.7}),
        (10.2, {"Senyum": 0.9, "HappyEyes.L": 0.4, "HappyEyes.R": 0.4}),
        (17.1, {"Senyum": 1.0, "HappyEyes.L": 0.7, "HappyEyes.R": 0.7}),
        (21.6, {"Senyum": 0.8}),
        (28.4, {"Senyum": 1.0, "Tertawa": 0.3,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (36.6, {"Senyum": 0.85, "Bangga": 0.4}),
        (42.5, {"Senyum": 1.0, "Bangga": 0.6,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (60.0, {"Senyum": 0.9, "HappyEyes.L": 0.5, "HappyEyes.R": 0.5}),
    ],
    "ayah": [
        (0, {"Lelah": 0.7, "Senyum": 0.25}),
        (18.0, {"Lelah": 0.8, "Senyum": 0.3}),
        (21.6, {"Senyum": 0.75, "Bangga": 0.4}),
        (25.1, {"Senyum": 0.9, "Kaget": 0.2}),
        (27.4, {"Senyum": 1.0, "Bangga": 0.6,
                "HappyEyes.L": 0.7, "HappyEyes.R": 0.7}),
        (36.6, {"Senyum": 0.8, "Bangga": 0.5}),
        (42.5, {"Senyum": 1.0, "Bangga": 0.7,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (60.0, {"Senyum": 0.9, "Bangga": 0.6,
                "HappyEyes.L": 0.5, "HappyEyes.R": 0.5}),
    ],
}
# eye look tracks: (t, {key: value})
LOOK = {
    "nara": [
        (0, {"LookUp": 0.8, "LookLeft": 0.4}), (6.0, {"LookUp": 0.6}),
        (7.0, {"LookRight": 0.0, "LookLeft": 0.7}), (16.8, {"LookLeft": 0.5}),
        (20.0, {"LookRight": 0.8}), (28.8, {"LookRight": 0.6}),
        (31.5, {"LookDown": 0.9}), (38.5, {"LookDown": 0.5}),
        (40.0, {"LookUp": 0.8, "LookLeft": 0.3}), (60.0, {"LookUp": 0.7}),
    ],
    "ibu": [
        (0, {"LookRight": 0.6}), (18.2, {"LookRight": 0.7}),
        (21.0, {"LookRight": 0.2}), (28.8, {"LookRight": 0.6}),
        (36.0, {"LookRight": 0.6, "LookDown": 0.3}),
        (42.5, {"LookRight": 0.6, "LookUp": 0.4}), (60.0, {"LookRight": 0.5}),
    ],
    "ayah": [
        (0, {"LookDown": 0.4}), (18.0, {"LookDown": 0.5}),
        (21.4, {"LookLeft": 0.8}), (28.8, {"LookLeft": 0.7}),
        (32.0, {"LookLeft": 0.5, "LookDown": 0.4}),
        (42.5, {"LookLeft": 0.6, "LookUp": 0.4}), (60.0, {"LookLeft": 0.5}),
    ],
}
VISEMES = ["AA", "E", "MBP", "I", "O", "TDN", "AA", "SZ", "U", "MBP", "E", "KG"]
RIGS = {"nara": "Nara • Rig", "ibu": "Ibu Sari • Rig", "ayah": "Ayah Bimo • Rig"}


def smooth(a, b, x):
    x = max(0.0, min(1.0, x))
    x = x * x * (3 - 2 * x)
    return a + (b - a) * x


def track(track_list, t):
    """Interpolate (t, value) list; value = tuple or dict or scalar."""
    if t <= track_list[0][0]:
        return track_list[0][1]
    if t >= track_list[-1][0]:
        return track_list[-1][1]
    for (t0, v0), (t1, v1) in zip(track_list, track_list[1:]):
        if t0 <= t <= t1:
            x = (t - t0) / max(t1 - t0, 1e-6)
            if isinstance(v0, dict):
                keys = set(v0) | set(v1)
                return {k: smooth(v0.get(k, 0.0), v1.get(k, 0.0), x) for k in keys}
            if isinstance(v0, (tuple, list)):
                return tuple(smooth(a, b, x) for a, b in zip(v0, v1))
            return smooth(v0, v1, x)
    return track_list[-1][1]


def set_ik_target(arm, bone_name, target):
    pb = arm.pose.bones[bone_name]
    delta = Vector(target) - pb.bone.head_local
    rot = pb.bone.matrix_local.to_3x3()
    pb.location = rot.transposed() @ delta


def blink_value(t, seed):
    rng = random.Random(seed)
    times = []
    x = rng.uniform(0.8, 2.2)
    while x < DUR:
        times.append(x)
        x += rng.uniform(2.0, 4.2)
    for bt in times:
        d = abs(t - bt)
        if d < 0.09:
            return 1.0 - d / 0.09
    return 0.0


def viseme_values(speaker, t):
    vals = {}
    for (a, b, sp) in VO:
        if sp == speaker and a <= t <= b:
            idx = int((t - a) / 0.115) % len(VISEMES)
            env = min(1.0, (t - a) / 0.15, (b - t) / 0.15 + 0.2)
            vals[VISEMES[idx]] = 0.85 * max(env, 0.0)
            # mouth mostly closed on MBP, open otherwise
            if VISEMES[idx] != "MBP":
                vals.setdefault("AA", 0.25 * env)
    return vals


def make_star():
    """Gold star sticker mesh at calendar star position."""
    cx, cy, cz = -0.24, 1.662, 1.904
    verts, faces = [], []
    for layer, y in enumerate((cy, cy - 0.016)):
        for i in range(10):
            r = 0.052 if i % 2 == 0 else 0.023
            ang = math.pi / 2 + i * math.pi / 5
            verts.append((cx + r * math.cos(ang), y, cz + r * math.sin(ang)))
    faces.append(tuple(range(9, -1, -1)))
    faces.append(tuple(range(10, 20)))
    for i in range(10):
        j = (i + 1) % 10
        faces.append((i, j, j + 10, i + 10))
    mesh = bpy.data.meshes.new("star_sticker_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("star_sticker", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("star_gold")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.95, 0.62, 0.05, 1)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.65, 0.10, 1)
    bsdf.inputs["Emission Strength"].default_value = 0.55
    bsdf.inputs["Roughness"].default_value = 0.4
    mesh.materials.append(mat)
    obj.location = (cx, cy, cz)
    # geometry is world-baked; shift so origin = sticker centre for scaling
    for v in mesh.vertices:
        v.co.x -= cx; v.co.y -= cy; v.co.z -= cz
    return obj


def main():
    bpy.ops.wm.open_mainfile(filepath=KEYFRAME)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = int(DUR * FPS)
    scene.render.fps = FPS

    arms = {k: bpy.data.objects[v] for k, v in RIGS.items()}
    # expression objects: mesh with shape keys parented under each rig
    expr = {}
    for key, arm in arms.items():
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data.shape_keys and \
                    o.parent == arm:
                expr[key] = o
        assert key in expr, f"no Expressions mesh for {key}"
        print(f"[ep1] {key} expressions on {expr[key].name}")

    # celengan group empty (shake) — parent all parts keeping transform
    cel = bpy.data.objects.new("celengan_group", None)
    scene.collection.objects.link(cel)
    cel.location = (-0.30, -0.43, 0.78)
    bpy.context.view_layer.update()
    for name in ("celengan_tabung", "celengan_lid", "celengan_base",
                 "celengan_slot", "celengan_star", "coin"):
        o = bpy.data.objects.get(name)
        if o:
            o.parent = cel
            o.matrix_parent_inverse = cel.matrix_world.inverted()

    old_star = bpy.data.objects.get("cal_star_1")
    if old_star:
        old_star.hide_render = True
    star = make_star()

    cam = scene.camera
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 3.2
    cam.data.lens = 27.0

    # clear any existing animation
    for o in bpy.data.objects:
        if o.animation_data:
            o.animation_data_clear()
        if o.type == "MESH" and o.data.shape_keys and \
                o.data.shape_keys.animation_data:
            o.data.shape_keys.animation_data_clear()

    step = 1  # key every frame at chosen fps: cheap, smooth
    for frame in range(1, int(DUR * FPS) + 1, step):
        t = (frame - 1) / FPS
        scene.frame_set(frame)

        # camera
        cam_loc = track([(c[0], c[1]) for c in CAM], t)
        cam_tgt = track([(c[0], c[2]) for c in CAM], t)
        cam.location = cam_loc
        direction = Vector(cam_tgt) - Vector(cam_loc)
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = direction.length
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
        cam.data.dof.keyframe_insert("focus_distance", frame=frame)

        for ci, key in enumerate(("nara", "ibu", "ayah")):
            arm = arms[key]
            loc = list(track(ARM_LOC[key], t))
            # idle breathing bob (Ayah extra bob while entering)
            bob = 0.006 * math.sin(t * 2.1 + ci * 2.0)
            if key == "ayah" and 18.0 < t < 21.2:
                bob += 0.02 * abs(math.sin((t - 18.0) * 5.5))
            loc[2] += bob
            arm.location = loc
            arm.keyframe_insert("location", frame=frame)

            for bone, tr in HANDS[key].items():
                target = list(track(tr, t))
                # Nara circling the date at the start
                if key == "nara" and bone == "hand_IK.R" and t < 4.5:
                    target[0] += 0.045 * math.cos(t * 2.6)
                    target[2] += 0.045 * math.sin(t * 2.6)
                # speaker gesture bounce
                for (a, b, sp) in VO:
                    if sp == key and a <= t <= b:
                        target[2] += 0.018 * math.sin((t - a) * 7.0)
                set_ik_target(arm, bone, target)
                arm.pose.bones[bone].keyframe_insert("location", frame=frame)
            for bone, target in POLES[key].items():
                set_ik_target(arm, bone, target)

            head = list(track(HEAD[key], t))
            head[2] += 0.02 * math.sin(t * 1.7 + ci * 1.3)   # idle tilt
            head[0] += 0.012 * math.sin(t * 2.1 + ci * 2.0)  # breathing
            for bone, frac in (("head", 1.0), ("neck", 0.35), ("spine", 0.22)):
                pb = arm.pose.bones[bone]
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = tuple(v * frac for v in head)
                pb.keyframe_insert("rotation_euler", frame=frame)

            # expressions: emotion + look + blink + visemes
            vals = {}
            vals.update(track(EMOTION[key], t))
            vals.update(track(LOOK[key], t))
            blink = blink_value(t, seed=100 + ci * 37)
            if blink > 0:
                vals["Blink.L"] = max(vals.get("Blink.L", 0), blink)
                vals["Blink.R"] = max(vals.get("Blink.R", 0), blink)
            vals.update(viseme_values(key, t))
            kb = expr[key].data.shape_keys.key_blocks
            for name in kb.keys():
                if name == "Basis":
                    continue
                kb[name].value = max(0.0, min(1.0, vals.get(name, 0.0)))
                kb[name].keyframe_insert("value", frame=frame)

        # celengan shake 32.8-35.8 + small settle
        shake = 0.0
        if 32.8 <= t <= 35.8:
            shake = math.sin((t - 32.8) * 22.0) * 0.05 * \
                min(1.0, (t - 32.8) / 0.3, (35.8 - t) / 0.4)
        cel.rotation_euler = (shake, shake * 0.6, 0.0)
        cel.location = (-0.30, -0.43, 0.78 + abs(shake) * 0.25)
        cel.keyframe_insert("rotation_euler", frame=frame)
        cel.keyframe_insert("location", frame=frame)

        # star sticker: scale in 41.6-42.6 with overshoot, pulse at end
        if t < 41.6:
            s = 0.001
        elif t < 42.6:
            x = (t - 41.6) / 1.0
            s = 0.001 + 1.15 * (x * x * (3 - 2 * x))
            if x > 0.8:
                s = 1.15 - 0.15 * (x - 0.8) / 0.2
        else:
            s = 1.0 + (0.10 * math.sin((t - 52.0) * 3.0) if t > 52.0 else 0.0)
        star.scale = (s, s, s)
        star.keyframe_insert("scale", frame=frame)

    # ---------------- Eevee cinematic ----------------
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    ee = scene.eevee
    for attr, val in (("use_gtao", False),  # software-GL speed; shadows carry contact grounding
                      ("use_soft_shadows", True), ("shadow_cube_size", "1024"),
                      ("taa_render_samples", 4), ("use_bloom", True),
                      ("bloom_threshold", 0.85), ("bloom_intensity", 0.35),
                      ("use_ssr", False)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception as e:
                print(f"[ep1] eevee {attr} skipped: {e}")
    vs = scene.view_settings
    vs.view_transform = "AgX"
    for look in ("Medium High Contrast", "Punchy", "None"):
        try:
            vs.look = look
            break
        except Exception:
            continue
    vs.exposure = 0.15

    # compositor glare (bloom on lamp/window) — Eevee Next has no bloom pass
    scene.use_nodes = False  # glare/bloom done in ffmpeg (software-GL speed)
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.threshold = 0.82
    glare.size = 7
    try:
        glare.quality = "HIGH"
    except Exception:
        pass
    mix = tree.nodes.new("CompositorNodeMixRGB")
    mix.blend_type = "ADD"
    mix.inputs[0].default_value = 0.35
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], mix.inputs[1])
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], mix.inputs[2])
    tree.links.new(mix.outputs["Image"], comp.inputs["Image"])

    res = int(os.environ.get("EP1_RES", "540"))
    scene.render.resolution_x = res
    scene.render.resolution_y = int(res * 16 / 9)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    bpy.ops.wm.save_as_mainfile(
        filepath=os.path.join(HERE, "ep1-sample.blend"))
    print(f"[ep1] built {DUR}s @ {FPS}fps, saved ep1-sample.blend")

    still = os.environ.get("EP1_STILL")
    if still:
        scene.frame_set(int(float(still) * FPS) + 1)
        scene.render.filepath = os.path.join(
            HERE, f"test-frame-{still}s.png")
        bpy.ops.render.render(write_still=True)
        print("[ep1] still:", scene.render.filepath)
    elif os.environ.get("EP1_RENDER"):
        frames_dir = os.environ.get(
            "EP1_FRAMES", os.path.join(HERE, "frames"))
        os.makedirs(frames_dir, exist_ok=True)
        scene.frame_start = int(os.environ.get("EP1_START", "1"))
        scene.frame_end = int(os.environ.get(
            "EP1_END", str(int(DUR * FPS))))
        scene.render.filepath = os.path.join(frames_dir, "f_")
        bpy.ops.render.render(animation=True)
        print("[ep1] frames done ->", frames_dir)


if __name__ == "__main__":
    main()
