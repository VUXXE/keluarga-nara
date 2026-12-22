"""
Keluarga Nara — Episode 1 SAMPLE animation (60s, 9:16, Eevee cinematic).

Reuses the kitchen in the checked-in sample and appends fresh models from
models/cast. Animates camera moves, IK hand gestures, head turns, idle
sway, facial controls (emotion/blink/look/viseme lip-sync),
celengan tabung shake, gold star sticker placement.

The animated dialogue and word captions use the same timing in performance.py.

Run:
  blender -b --python build_ep1_sample.py            # build + save .blend
  EP1_RENDER=1 blender -b --python build_ep1_sample.py   # + render frames
Env: EP1_KEYFRAME (optional source scene), EP1_OUTPUT (destination .blend),
     EP1_FPS (24), EP1_RES (720), EP1_START/EP1_END (frame range),
     EP1_FRAMES (output dir), EP1_STILL=<seconds> render one test frame.
"""
import bpy
import math
import os
import random
import sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animated_eyes import install_eyes
from hand_animation import move_bank, pin_contacts, pose_hands
from kitchen_details import dress_kitchen
from performance import captions

SAMPLE = os.path.join(HERE, "ep1-sample.blend")
KEYFRAME = os.path.abspath(os.environ.get("EP1_KEYFRAME", SAMPLE))
OUTPUT = os.path.abspath(os.environ.get("EP1_OUTPUT", SAMPLE))
CAST = os.path.abspath(os.path.join(HERE, "..", "..", "models", "cast"))
FPS = int(os.environ.get("EP1_FPS", "24"))
DUR = 60.0

# ---------------------------------------------------------------- timeline
WORDS = [(a/100, b/100, speaker.lower(), word.lower())
         for a, b, speaker, word in captions() if speaker != "Narrator"]

# camera: (t, location, target)
CAM = [
    (0.0, (-.53, .38, 1.56), (-.075, 1.56, 1.37)),
    (3.8, (-.46, .22, 1.53), (-.055, 1.53, 1.34)),
    (6.5,  (0.04, -2.42, 1.72), (0.04, 0.70, 1.18)),    # family wide (keyframe)
    (9.5,  (-0.28, -1.80, 1.62), (-0.28, 0.75, 1.22)),  # push Ibu/Nara
    (16.5, (-0.20, -1.95, 1.65), (-0.15, 0.75, 1.20)),
    (19.5, (0.10, -2.30, 1.70), (0.10, 0.70, 1.18)),    # Ayah enters
    (22.5, (.49, -.96, 1.56), (.50, 1.15, 1.24)),
    (26.2, (.48, -.52, 1.50), (.50, 1.14, 1.27)),
    (29.0, (.45, -.68, 1.51), (.50, 1.10, 1.26)),
    (30.25 - 1 / FPS, (.30, -1.29, 1.65), (.33, 1.05, 1.17)),
    (30.25, (-.21, -1.12, 1.44), (-.25, .04, 1.12)),  # cut to the table
    (33.8, (-.22, -.88, 1.43), (-.25, .015, 1.13)),
    (38.75 - 1 / FPS, (-.19, -1.03, 1.47), (-.25, .03, 1.12)),
    (38.75, (-.47, .16, 1.58), (-.02, 1.47, 1.33)),  # return to the stool
    (41.9, (-.53, .51, 1.55), (-.065, 1.54, 1.39)),
    (43.5, (-.49, .49, 1.56), (-.07, 1.55, 1.4)),
    (43.75, (-.56, .36, 1.60), (-.07, 1.55, 1.39)),
    (52.5, (-.01, -1.80, 1.64), (.057, .88, 1.26)),
    (54.45, (-.055, -1.92, 1.71), (.059, .91, 1.28)),
    (56.75, (-.49, .11, 1.65), (-.045, 1.63, 1.46)),
    (60.0, (-.53, .38, 1.56), (-.075, 1.56, 1.37)),
]

# Hard cuts to the listener or speaker alternate with the moving family shot.
# Each insert uses a distinct physical camera path and focus distance.
INSERTS = [
    (7.48, 10.67, (-.295, .34, 1.47), (-.255, .49, 1.42), (.066, 1.226, 1.236)),
    (10.67, 13.56, (-.315,-.106,1.51), (-.346,.026,1.505), (-.656,.63,1.33)),
    (16.53, 17.91, (-.194,.405,1.47), (-.21,.466,1.44), (.125,1.234,1.252)),
    (19.48, 21.37, (.45,-1.075,1.55), (.49,-.74,1.54), (.592,1.18,1.26)),
    (26.96, 27.87, (.482,.71,1.29), (.482,.739,1.29), (.486,1.06,1.23)),
    (29.0, 30.25, (-.085,.407,1.48), (-.103,.526,1.47), (.126,1.245,1.265)),
    (30.25, 31.82, (-.427,-.074,1.41), (-.483,.025,1.39), (-.698,.65,1.287)),
    (35.39, 37.13, (-.411,-.044,1.45), (-.407,-.103,1.439), (-.701,.65,1.292)),
    (43.75, 45.0, (-.41,-.048,1.43),(-.437,.01,1.47),(-.684,.64,1.307)),
    (45., 47.015, (-.382,.731,1.42),(-.372,.772,1.41),(.055,1.318,1.269)),
    (47.015, 48.93, (-.41,-.009,1.456),(-.377,.048,1.42),(-.67,.665,1.318)),
    (48.93, 50.135, (-.358,.756,1.468),(-.282,.834,1.406),(.039,1.32,1.295)),
    (50.135, 52.50, (-.384,-1.04,1.52), (-.346,-1.16,1.555), (-.366,.80,1.278)),
]

# head euler (pitch, yaw, tilt): (t, xyz)
HEAD = {
    "nara": [
        (0, (.02, -.32, .04)), (4.4, (.01, -.31, .07)),
        (6.9, (-.02, -.31, .10)), (7.79, (-.055,-.17,.14)), (8.68,(.044,-.22,.051)),
        (9.71,(-.095,-.216,.115)), (10.42,(.031,-.214,.095)), (13.4, (.02, -.29, .08)),
        (16.8, (-.04, -.22, .14)), (19.9, (-.04, .36, .05)),
        (20.27, (-.135, .35, .115)), (20.74, (.033,.35,.081)),
        (21.23, (-.058,.31,.049)), (25.5, (-.025, .34, .07)), (26.75, (.075, .35, .055)),
        (28.5, (-.04, .31, .08)), (29.4, (.025,-.36,.11)), (30.25 - 1 / FPS, (.18, -.275, .09)),
        (30.25, (.23, -.05, .04)), (32.3, (.26, .045, .05)),
        (33.4, (.18, -.075, .115)), (33.95, (.09,-.24,.224)),
        (34.44, (.151,-.102,.18)), (35.33, (-.052,-.376,.125)), (35.75, (.12, -.12, .07)),
        (36.6, (.2, -.06, .06)), (38.75 - 1 / FPS, (.13, .05, .08)),
        (38.75, (.04, -.28, .05)), (40.9, (-.18, -.32, .04)),
        (42.6, (-.17, -.33, .05)), (44.7, (-.065, .12, .06)),
        (45.22, (-.043, -.27, .12)), (46.35, (.043, -.24, .15)),
        (46.72, (-.072, -.24, .14)), (48.45, (-.031, -.26, .07)),
        (48.92, (.083, -.26, .10)), (49.21, (-.108, -.26, .12)),
        (49.66, (.05, -.27, .055)), (49.98, (-.025, -.24, .07)),
        (51.21, (.07, -.235, .084)), (51.45, (-.035, -.25, .105)),
        (52.61, (-.015, -.25, .095)), (54.58, (-.145, -.33, .04)),
        (60.0, (-.09, -.33, .05)),
    ],
    "ibu": [
        (0, (0.0, 0.14, -0.08)), (7.0, (0.04, 0.25, -0.08)),     # to Nara
        (13.6, (0.06, 0.28, -0.06)), (18.2, (0.02, 0.26, -0.08)),
        (21.0, (0.0, -0.05, -0.05)), (28.8, (0.02, 0.18, -0.08)),
        (30.25, (.016,.16,-.049)), (30.98, (.16,.28,-.18)), (31.67,(.12,.24,-.12)),
        (35.34, (.135,.27,-.09)), (35.65, (.026,.23,-.064)),
        (36.25, (.19,.25,-.065)), (36.51, (.061,.25,-.09)),
        (42.5, (-0.06, 0.24, -0.06)), (44.38, (.08,.22,-.14)),
        (46.95, (.027,.21,-.08)), (47.73, (.075,.23,-.14)), (48.7, (-.06,.19,-.17)),
        (49.9, (.04,.22,-.06)), (50.26, (-.145,.214,-.065)),
        (50.54, (.119,.24,-.032)), (50.79, (-.075,.212,-.05)),
        (51.35, (.113,.18,-.08)), (51.68, (-.017,.221,-.103)),
        (60.0, (-0.04, 0.20, -0.06)),
    ],
    "ayah": [
        (0, (0.08, -0.10, 0.05)), (18.0, (0.10, -0.05, 0.03)),   # tired enter
        (21.4, (.06, -.22, .05)), (26.8, (.14, -.17, .045)),
        (27.55, (.12, -.18, .06)), (28.8, (.035, -.21, .07)),  # to Nara
        (32.0, (0.14, -0.18, 0.04)), (42.5, (-0.05, -0.22, 0.05)),
        (60.0, (-0.03, -0.20, 0.05)),
    ],
}
# The table insert and calendar shot have separate blocking at the edit.
ARM_LOC = {
    "nara": [(0, (.076, 1.356, .37)), (4.55, (.076, 1.356, .37)),
             (6.5, (.126, 1.26, .37)), (20.5, (.16, 1.26, .37))],
    "ibu": [(0, (-.74, .68, 0))],
    "ayah": [(18.0, (1.75, .85, 0)), (21.2, (.9, 1.18, 0))],
}
YAW = {
    "nara": [(4.48, -74), (6.43, -11), (18.36, -11), (20.48, 9)],
    "ibu": [(0, 10)],
    "ayah": [(18, -12), (21.35, -31)],
}

# emotion shape-key tracks: (t, {key: value})
EMOTION = {
    "nara": [
        (0, {"Bingung": 0.55, "Senyum": 0.2}),
        (7.0, {"Bingung": 0.8, "Kaget": 0.25}),
        (10.2, {"Bingung": 0.45, "Senyum": 0.25}),
        (16.2, {"Kaget": 0.55, "Senyum": 0.4}),
        (17.5, {"Senyum": 0.85, "HappyEyes.L": 0.5, "HappyEyes.R": 0.5}),
        (21.6, {"Kaget": 0.5, "Senyum": 0.5}),
        (26.2, {"Senyum": 0.9, "Bangga": 0.4}),
        (28.4, {"Senyum": 1.0, "Tertawa": 0.35,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (32.0, {"Senyum": 0.35, "Bingung": 0.3}),
        (33.72, {"Bingung":.94, "Kaget":.25}),
        (35.15, {"Bingung":.64, "Kaget":.63}),
        (36.6, {"Senyum": 0.55, "Bangga": 0.5}),
        (40.0, {"Senyum": 0.8, "Bangga": 0.6}),
        (42.5, {"Senyum": 1.0, "Tertawa": 0.4, "Bangga": 0.7,
                "HappyEyes.L": 0.9, "HappyEyes.R": 0.9}),
        (44.65, {"Senyum":.62, "Bingung":.3}),
        (46.65, {"Kaget":.62, "Senyum":.41}), (48.63, {"Senyum":.8}),
        (49.08, {"Kaget":.78,"Bangga":.45}),
        (49.89, {"Senyum":1., "Tertawa":.61, "HappyEyes.L":.85,"HappyEyes.R":.85}),
        (51.57, {"Senyum":1., "Tertawa":.72, "HappyEyes.L":1., "HappyEyes.R":1.}),
        (53.05, {"Senyum":.94, "Bangga":.66}),
        (60.0, {"Senyum": 0.9, "Bangga": 0.6,
                "HappyEyes.L": 0.6, "HappyEyes.R": 0.6}),
    ],
    "ibu": [
        (0, {"Senyum": 0.7}),
        (10.2, {"Senyum": 0.9, "HappyEyes.L": 0.4, "HappyEyes.R": 0.4}),
        (17.5, {"Senyum": 1.0, "HappyEyes.L": 0.7, "HappyEyes.R": 0.7}),
        (21.6, {"Senyum": 0.8}),
        (28.4, {"Senyum": 1.0, "Tertawa": 0.3,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (30.92, {"Senyum":.44, "Bingung":.49, "Kaget":.32}),
        (35.43, {"Senyum":1., "HappyEyes.L":.82, "HappyEyes.R":.82}),
        (36.6, {"Senyum": 0.85, "Bangga": 0.4}),
        (42.5, {"Senyum": 1.0, "Bangga": 0.6,
                "HappyEyes.L": 0.8, "HappyEyes.R": 0.8}),
        (46.77, {"Senyum":.7}), (48.65, {"Senyum":.54,"Bingung":.37}),
        (49.75, {"Kaget":.79,"Senyum":.42}),
        (50.28, {"Tertawa":.95,"Senyum":1.,"HappyEyes.L":1.,"HappyEyes.R":1.}),
        (51.1, {"Tertawa":.62,"Senyum":1.,"HappyEyes.L":.8,"HappyEyes.R":.8}),
        (52.26, {"Senyum":1.,"HappyEyes.L":.62,"HappyEyes.R":.62}),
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
        (44.65, {"Senyum":.62, "Bingung":.3}),
        (46.65, {"Kaget":.62, "Senyum":.41}), (48.63, {"Senyum":.8}),
        (49.08, {"Kaget":.78,"Bangga":.45}),
        (49.89, {"Senyum":1., "Tertawa":.61, "HappyEyes.L":.85,"HappyEyes.R":.85}),
        (51.57, {"Senyum":1., "Tertawa":.72, "HappyEyes.L":1., "HappyEyes.R":1.}),
        (53.05, {"Senyum":.94, "Bangga":.66}),
        (60.0, {"Senyum": 0.9, "Bangga": 0.6,
                "HappyEyes.L": 0.5, "HappyEyes.R": 0.5}),
    ],
}
# eye look tracks: (t, {key: value})
LOOK = {
    "nara": [
        (0, {"LookUp": 0.8, "LookRight": 0.4}), (6.0, {"LookUp": 0.6}),
        (7., {"LookRight": .7}), (8.07, {"LookRight": .64}),
        (8.27, {"LookRight": .23, "LookUp": .96}),  # check the calendar
        (8.85, {"LookRight": .32, "LookUp": .8}), (9.04, {"LookRight": .76}),
        (10.22, {"LookRight": .62, "LookUp": .22}), (10.45, {"LookRight": .71}),
        (16.8, {"LookRight": .5}), (18.45, {"LookRight": .6}),
        (18.68, {"LookLeft": .94, "LookUp": .39}),
        (20.0, {"LookLeft": 0.8}), (25.55, {"LookLeft": .7}),
        (26.58, {"LookLeft": .54, "LookDown": .66}), (28.52, {"LookLeft": .7}),
        (29.22, {"LookRight":.77}), (31.5, {"LookDown": 0.9}),
        (33.55, {"LookDown":.86}), (33.84, {"LookRight":.27, "LookDown":.34}),
        (34.1, {"LookDown":.8}), (34.55, {"LookDown":.69}),
        (34.77, {"LookRight":.72, "LookUp":.61}), (35.38, {"LookRight":.74, "LookUp":.55}),
        (36.29, {"LookDown":.71}), (38.5, {"LookDown": 0.5}),
        (40.0, {"LookUp": 0.8, "LookRight": 0.3}), (43.27, {"LookUp":.75}),
        (44.33, {"LookRight":.76}), (45.47, {"LookRight":.69}),
        (45.73, {"LookUp":.87, "LookRight":.37}), (46.11, {"LookUp":.79, "LookRight":.41}),
        (46.29, {"LookRight":.81}), (48.57, {"LookRight":.75}),
        (48.95, {"LookDown":.71}), (49.1, {"LookDown":.59}),
        (49.31, {"LookRight":.78, "LookUp":.32}), (49.56, {"LookRight":.77}),
        (52.5, {"LookRight":.68}), (54.1, {"LookUp":.82}), (60.0, {"LookUp": 0.7}),
    ],
    "ibu": [
        (0, {"LookLeft": .6}), (11.38, {"LookLeft": .52}),
        (11.63, {"LookLeft": .34, "LookUp": .68}), (12.36, {"LookLeft": .36, "LookUp": .62}),
        (12.6, {"LookLeft": .61}), (18.2, {"LookLeft": .7}),
        (21.0, {"LookLeft": 0.2}), (28.8, {"LookLeft": 0.6}),
        (30.79, {"LookLeft": .73}), (31.04, {"LookLeft": .26, "LookDown": .82}),
        (35.4, {"LookLeft": .31, "LookDown": .61}), (35.62, {"LookLeft": .77}),
        (36.1, {"LookLeft": .6, "LookDown": .3}),
        (42.5, {"LookLeft": .6, "LookUp": .4}), (44.43, {"LookLeft": .63}),
        (47.63, {"LookLeft": .52}), (47.86, {"LookDown": .46, "LookLeft": .29}),
        (48.32, {"LookDown": .38, "LookLeft": .33}), (48.52, {"LookLeft": .68}),
        (60.0, {"LookLeft": .5}),
    ],
    "ayah": [
        (0, {"LookDown": 0.4}), (18.0, {"LookDown": 0.5}),
        (21.4, {"LookRight": 0.8}), (25.8, {"LookRight": .65}),
        (26.8, {"LookRight": .55, "LookDown": .7}), (28.5, {"LookRight": .7}),
        (32.0, {"LookRight": 0.5, "LookDown": 0.4}),
        (42.5, {"LookRight": 0.6, "LookUp": 0.4}), (60.0, {"LookRight": 0.5}),
    ],
}
PHONEMES = dict(zip("aiueo", ("AA","I","U","E","O")))
PHONEMES.update({c:key for chars,key in [("mbp","MBP"),("tdnlr","TDN"),("sz","SZ"),("kg","KG")]
                 for c in chars})
RIGS = {"nara": "Nara • Rig", "ibu": "Ibu Sari • Rig", "ayah": "Ayah Bimo • Rig"}


def load_cast(scene):
    """Keep the shot's blocking and stance, replacing the rigs and their meshes."""
    placement = {}
    old = set()
    for key, name in RIGS.items():
        rig = scene.objects[name]
        stance = {p.name: p.matrix_basis.copy() for p in rig.pose.bones
                  if p.name == "hips" or p.name.startswith(("foot_IK.", "knee_pole."))}
        placement[key] = rig.rotation_euler.copy(), rig.scale.copy(), stance
        group = scene.collection.children[name.split(" • ")[0]]
        old.update([group, *group.children_recursive, rig, *rig.children])
        old.update(p.custom_shape for p in rig.pose.bones if p.custom_shape)
    bpy.data.batch_remove(old)
    bpy.data.orphans_purge(do_recursive=True)

    arms = {}
    for key, name in RIGS.items():
        character = name.split(" • ")[0]
        path = os.path.join(CAST, character.lower().replace(" ", "-") + ".blend")
        with bpy.data.libraries.load(path, link=False, relative=True) as (src, dst):
            dst.collections = [character]
            # Finger presets use the same local angles on all three rigs.
            if key == "nara":
                dst.actions = [a for a in src.actions if a.startswith("Jari • ")
                               and a not in bpy.data.actions]
        group = dst.collections[0]
        scene.collection.children.link(group)
        arm = arms[key] = group.objects[name]
        arm.rotation_euler, arm.scale, stance = placement[key]
        for bone, basis in stance.items():
            arm.pose.bones[bone].matrix_basis = basis
    # Keep the new mesh and rig, with the episode's muted sage palette.
    palette = {"Kerudung": (.32, .50, .27), "Lipatan": (.13, .25, .14),
               "Tepi kerudung": (.47, .64, .375), "Nara • Top": (.105, .27, .155),
               "Nara • Footwear": (.096, .228, .123), "Manset": (.07, .15, .088)}
    for mat in {m for o in arms["nara"].children for m in o.data.materials}:
        color = palette.get(mat.name.split(".")[0])
        if color:
            mat.diffuse_color = (*color, 1)
            mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    return arms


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
    # Break each word into mouth shapes. Hold closures for bilabials and leave
    # rests on long pauses instead of cycling the mouth throughout a line.
    for a, b, who, word in WORDS:
        if who != speaker or t < a or t >= b:
            continue
        phones = [PHONEMES[c] for c in word if c in PHONEMES]
        duration = min(b-a, .14 + len(phones)*.105)
        u = (t-a)/duration
        if u >= 1:
            return {}
        phone = phones[int(u*len(phones))]
        weight = min(1., .45 + (t-a)*16, (duration-t+a)*14)
        vals = {phone: .83*weight}
        if phone not in ("MBP", "AA"):
            vals["AA"] = .28*weight
        return vals
    return {}


def setup_view(scene, arm):
    # Open on Nara's reaction. Material Preview displays the animated irises.
    scene.frame_set(1 + round(46.65 * FPS))
    for obj in scene.objects:
        if obj.hide_render and obj.name.startswith(("chair_far_", "cal_star_")):
            obj.hide_set(True)
    for mat in bpy.data.materials:
        bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.use_nodes else None
        if bsdf:
            mat.diffuse_color = bsdf.inputs["Base Color"].default_value
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = "MATERIAL"
            space.shading.color_type = "MATERIAL"
            space.shading.show_specular_highlight = False
            space.shading.show_cavity = True
            space.shading.cavity_type = "BOTH"
            view = space.region_3d
            view.view_perspective = "CAMERA"
            view.view_location = (0, .68, 1.25)
            view.view_rotation = Vector((0, 4.25, -.57)).to_track_quat("-Z", "Y")
            view.view_distance = 3.68


def main():
    bpy.ops.wm.open_mainfile(filepath=KEYFRAME)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = int(DUR * FPS)
    scene.render.fps = FPS

    arms = load_cast(scene)

    pose_hands(arms, FPS)
    cel = scene.objects["celengan_group"]
    cel.animation_data_clear()
    cel.scale = (.88,) * 3
    star = scene.objects["star_sticker"]
    star.animation_data_clear()
    star.location = (-.12, 1.662, 1.435)
    coin = scene.objects["coin"]
    coin.animation_data_clear()
    # The same stool is at the table in the insert. Move its entire assembly at the cut.
    stool = [obj for obj in scene.objects if obj.name.startswith("stool_")]
    for obj in stool:
        obj.animation_data_clear()
    # Release the old action names before keying the stool again on rebuild.
    bpy.data.orphans_purge(do_recursive=True)
    for obj in stool:
        for t, offset in [(0, (0, 0, 0)), (30.25, (-.32, -1.133, -.013)), (38.75, (0, 0, 0))]:
            obj.location = offset
            obj.keyframe_insert("location", frame=1 + round(t * FPS))
        for fc in obj.animation_data.action.fcurves:
            for point in fc.keyframe_points:
                point.interpolation = "CONSTANT"

    for label, t in (("Kalender", 0), ("Nara dan Ibu", 7), ("Janji", 25.2),
                     ("Celengan", 30.25), ("Bintang", 38.75)):
        if label not in scene.timeline_markers:
            scene.timeline_markers.new(label, frame=1 + round(t * FPS))

    cam = scene.camera
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 3.2
    cam.data.lens = 27.0

    cam.animation_data_clear()
    cam.data.animation_data_clear()
    bpy.data.orphans_purge(do_recursive=True)

    # Match the table close-up to the camera cut. Keep Ayah clear of the edge.
    for frame in range(1, scene.frame_end + 1):
        t = (frame - 1) / FPS

        # camera
        cam_loc = track([(c[0], c[1]) for c in CAM], t)
        cam_tgt = track([(c[0], c[2]) for c in CAM], t)
        for start, end, first, last, focus in INSERTS:
            if start <= t < end:
                cam_loc = Vector(first).lerp(Vector(last), (t-start)/(end-start))
                cam_tgt = focus
                break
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
            yaw = track(YAW[key], t)
            if key == "nara" and t >= 30.25:
                if t < 38.75:
                    loc, yaw = [-.25, .147, .357], 0
                else:
                    loc = [.076, 1.356, .37]
                    yaw = track([(42.87,-74), (44.7,-24), (45.3,-17),
                                 (51.92,-17), (54.63,-74)], t)
            if key == "ayah" and 30.25 <= t < 38.75:
                loc[0] += .25
            if key == "ayah" and 18.0 < t < 21.2:
                loc[2] += .017 * math.sin((t - 18) * math.pi / .8) ** 2
            arm.rotation_euler.z = math.radians(yaw)
            arm.keyframe_insert("rotation_euler", index=2, frame=frame)
            arm.location = loc
            arm.keyframe_insert("location", frame=frame)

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
            if key == "ibu" and 50.18 < t < 51.1:
                vals["AA"] = .12 + .57 * math.sin((t - 50.18) * 10.6)**2
            blink = blink_value(t, seed=100 + ci * 37)
            if blink > 0:
                vals["Blink.L"] = max(vals.get("Blink.L", 0), blink)
                vals["Blink.R"] = max(vals.get("Blink.R", 0), blink)
            vals.update(viseme_values(key, t))
            # The cast's drivers read these pose properties. Keying the mesh
            # directly would compete with the drivers and freeze the face.
            for control in ("Emosi", "Mata", "Bibir"):
                pb = arm.pose.bones[control]
                for name in pb.keys():
                    pb[name] = max(0.0, min(1.0, vals.get(name, 0.0)))
                    pb.keyframe_insert(f'["{name}"]', frame=frame)

        move_bank(cel, arms["nara"], t, frame, track)
        coin.location.z = track([(31.82, 1.13), (32.11, .986)], t)
        coin.keyframe_insert("location", index=2, frame=frame)

    pin_contacts(arms, scene, FPS)
    # Carry the sticker on the fingertip, press it flat, then leave it on the paper.
    nara = arms["nara"]
    for frame in range(1 + round(38.75 * FPS), 2 + round(41.65 * FPS)):
        scene.frame_set(frame)
        fingertip = nara.matrix_world @ nara.pose.bones["Index.02.R"].tail
        star.location = fingertip + Vector((0, .02, 0))
        star.keyframe_insert("location", frame=frame)
    for t, scale in [(38.75 - 1 / FPS, 0), (38.75, 1), (41.65, 1), (42, .97), (42.44, 1)]:
        star.scale = (scale,) * 3
        star.keyframe_insert("scale", frame=1 + round(t * FPS))

    # Inherit the approved AgX grade and glare compositor from the kitchen.
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    res = int(os.environ.get("EP1_RES", "720"))
    scene.render.resolution_x = res
    scene.render.resolution_y = int(res * 16 / 9)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    dress_kitchen(scene)
    install_eyes(arms)
    setup_view(scene, arms["nara"])
    scene.render.filepath = "//frames/f_"
    bpy.ops.wm.save_as_mainfile(filepath=OUTPUT, relative_remap=False)
    print(f"[ep1] built {DUR}s @ {FPS}fps, saved {OUTPUT}")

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
