"""Episode 1 hand poses. Locations are metres in rig space, rotations local XYZ degrees."""
import math

import bpy
from mathutils import Vector

# Each row gives the wrist target and its orientation. Separate timing on the
# two sides lets one hand start a thought while the other is still settling.
HANDS = {
    ("nara", "R"): [
        (0, (-.20, -.17, .79), (6, 12, 50)),
        (.52, (-.224, -.162, .85), (18, 8, 36)),
        (3.85, (-.224, -.162, .85), (18, 8, 36)),
        (4.45, (-.234, -.145, .825), (8, 15, 51)),
        (5.2, (-.246, -.165, .685), (-28, 20, 54)),
        (6.4, (-.185, -.10, .538), (-70, 9, 27)),
        (6.9, (-.176, -.106, .548), (-67, 12, 32)),
        (7.46, (-.222, -.209, .71), (-5, 15, 60)),
        (7.8, (-.258, -.235, .757), (16, 26, 56)),
        (8.29, (-.223, -.223, .698), (1, 22, 59)),
        (9.22, (-.288, -.21, .788), (17, 31, 42)),
        (9.54, (-.277, -.225, .782), (14, 26, 45)),
        (10.5, (-.182, -.125, .554), (-60, 16, 34)),
        (14.8, (-.188, -.114, .542), (-66, 9, 33)),
        (15.7, (-.178, -.118, .556), (-61, 13, 40)),
        (16.18, (-.249, -.211, .729), (8, 25, 55)),
        (16.57, (-.305, -.183, .797), (24, 34, 36)),
        (17.08, (-.292, -.187, .771), (13, 28, 42)),
        (17.94, (-.207, -.137, .582), (-54, 19, 39)),
        (19.5, (-.205, -.108, .554), (-64, 8, 32)),
        (21.6, (-.168, -.164, .613), (-42, 19, 46)),
        (24.75, (-.18, -.137, .56), (-56, 12, 40)),
        (26.27, (-.15, -.184, .645), (-24, 27, 58)),
        (28.64, (-.153, -.17, .637), (-29, 28, 57)),
        (30.25, (-.192, -.101, .545), (-65, 12, 29)),
        (38.75, (-.185, -.144, .682), (-18, 19, 57)),
        (39.48, (-.218, -.204, .786), (18, 12, 52)),
        (40.19, (-.224, -.17, .928), (32, 8, 41)),
        (41.62, (-.29, -.103, 1.064), (34, 4, 22)),
        (42.35, (-.29, -.103, 1.064), (34, 4, 22)),
        (42.83, (-.231, -.127, .978), (28, 10, 36)),
        (43.55, (-.176, -.16, .762), (-8, 19, 58)),
        (44.57, (-.175, -.098, .534), (-69, 8, 28)),
        (45.12, (-.21,-.219,.712), (3,19,51)),
        (45.74, (-.298,-.196,.794), (21,31,37)),
        (46.38, (-.244,-.231,.753), (12,39,41)),
        (47.08, (-.182,-.112,.551), (-66,16,30)),
        (48.64, (-.178,-.116,.555), (-63,15,33)),
        (49.01, (-.188,-.184,.794), (13,17,48)),
        (49.42, (-.143,-.213,.912), (41,15,42)),
        (49.86, (-.152,-.216,.878), (29,21,38)),
        (50.65, (-.196,-.135,.692), (-19,28,51)),
        (51.29, (-.176,-.1,.538), (-65,16,31)),
    ],
    ("nara", "L"): [
        (0, (.171, -.094, .542), (-69, -8, -25)),
        (4.2, (.192, -.101, .558), (-64, -10, -33)),
        (5.57, (.219, -.116, .566), (-60, -16, -30)),
        (7.36, (.17, -.117, .551), (-65, -13, -33)),
        (8.73, (.196, -.16, .623), (-31, -27, -48)),
        (9.46, (.22, -.187, .67), (-7, -31, -52)),
        (10.88, (.181, -.112, .554), (-63, -14, -29)),
        (15.84, (.185, -.095, .54), (-68, -11, -22)),
        (16.36, (.241, -.19, .696), (-2, -32, -51)),
        (16.78, (.285, -.191, .76), (21, -39, -43)),
        (17.3, (.268, -.184, .737), (11, -29, -47)),
        (18.31, (.188, -.105, .546), (-64, -14, -32)),
        (22.5, (.204, -.13, .58), (-53, -18, -39)),
        (25.14, (.167, -.12, .552), (-61, -17, -42)),
        (25.55, (.158, -.181, .64), (-30, -22, -57)),
        (26.06, (.168, -.222, .813), (36, -27, -58)),
        (26.36, (.186, -.221, .881), (58, -32, -54)),
        (26.72, (.217, -.22, .859), (49, -37, -48)),
        (27.18, (.259, -.228, .875), (43, -40, -42)),
        (28.48, (.259, -.228, .875), (43, -40, -42)),
        (28.92, (.226, -.214, .841), (38, -32, -48)),
        (29.54, (.225, -.183, .649), (-19, -20, -47)),
        (30.25, (.182, -.11, .549), (-60, -12, -32)),
        (38.75, (.183, -.14, .628), (-32, -20, -43)),
        (40.4, (.196, -.154, .678), (-16, -26, -51)),
        (41.78, (.211, -.153, .706), (-2, -28, -54)),
        (43.76, (.17, -.107, .545), (-68, -12, -31)),
        (45.28, (.185,-.13,.57), (-48,-14,-41)),
        (46.17, (.25,-.211,.727), (15,-34,-46)),
        (46.56, (.27,-.183,.701), (11,-22,-49)),
        (47.29, (.174,-.12,.548), (-62,-9,-29)),
        (49.6, (.225,-.169,.632), (-22,-13,-36)),
        (51.07, (.178,-.11,.547), (-65,-12,-34)),
    ],
    ("ibu", "L"): [
        (0, (.238, -.174, .766), (-51, -31, -47)),
        (6.65, (.255, -.192, .789), (-47, -29, -52)),
        (9.65, (.238, -.177, .753), (-57, -26, -41)),
        (10.18, (.271, -.235, .966), (8, -35, -59)),
        (10.72, (.332, -.251, 1.132), (36, -21, -57)),
        (11.38, (.306, -.244, 1.057), (17, -30, -61)),
        (12.27, (.382, -.219, 1.185), (46, -12, -48)),
        (12.73, (.368, -.23, 1.16), (36, -15, -51)),
        (13.63, (.271, -.207, .912), (-5, -38, -61)),
        (14.25, (.279, -.246, .978), (9, -34, -60)),
        (15.21, (.37, -.245, 1.089), (25, -27, -53)),
        (15.88, (.355, -.25, 1.065), (19, -29, -57)),
        (16.73, (.241, -.192, .8), (-39, -32, -50)),
        (17.34, (.236, -.212, .856), (-18, -36, -55)),
        (17.96, (.18, -.239, 1.065), (29, -26, -65)),
        (18.58, (.186, -.226, 1.049), (24, -31, -63)),
        (19.71, (.234, -.18, .767), (-52, -24, -48)),
        (27.8, (.25, -.173, .803), (-44, -26, -52)),
        (31.3, (.213, -.174, .764), (-56, -26, -46)),
        (37.32, (.232, -.195, .808), (-37, -34, -57)),
        (42.6, (.314, -.237, .964), (6, -30, -57)),
        (44.8, (.231, -.165, .751), (-58, -20, -44)),
        (46.95, (.244,-.174,.775), (-53,-24,-49)),
        (47.63, (.323,-.232,1.105), (26,-27,-55)),
        (48.28, (.376,-.227,1.136), (32,-25,-53)),
        (49.12, (.29,-.205,.895), (-11,-32,-46)),
        (50.43, (.197,-.238,1.12), (35,-29,-55)),
        (51.12, (.19,-.249,1.095), (25,-28,-61)),
        (51.62, (.336,-.233,1.077), (28,-26,-54)),
        (52.82, (.242,-.175,.77), (-56,-24,-46)),
    ],
    ("ibu", "R"): [
        (0, (-.231, -.158, .744), (-59, 26, 47)),
        (9.85, (-.241, -.172, .771), (-54, 31, 49)),
        (11.56, (-.196, -.218, .89), (-17, 39, 62)),
        (13.77, (-.218, -.183, .8), (-47, 32, 54)),
        (14.87, (-.285, -.241, .93), (-2, 28, 54)),
        (15.77, (-.266, -.216, .888), (-15, 30, 54)),
        (17.23, (-.206, -.173, .756), (-56, 32, 48)),
        (21.7, (-.247, -.141, .738), (-62, 25, 44)),
        (28.45, (-.222, -.181, .783), (-49, 33, 54)),
        (36.8, (-.245, -.145, .736), (-64, 23, 39)),
        (42.7, (-.224, -.202, .826), (-41, 37, 52)),
        (45, (-.23, -.165, .747), (-55, 26, 45)),
    ],
    ("ayah", "R"): [
        (0, (-.237, -.088, .796), (-73, 9, 29)),
        (18, (-.24, -.076, .795), (-74, 7, 27)),
        (18.6, (-.26, -.14, .818), (-61, 12, 33)),
        (19.34, (-.234, .03, .79), (-85, 10, 18)),
        (20.1, (-.262, -.167, .84), (-52, 15, 39)),
        (20.83, (-.247, -.026, .787), (-81, 7, 21)),
        (21.37, (-.236, -.116, .809), (-67, 12, 27)),
        (21.97, (-.215, -.257, 1.027), (6, 32, 63)),
        (22.57, (-.173, -.223, 1.154), (31, 24, 63)),
        (23.28, (-.195, -.258, 1.118), (23, 32, 63)),
        (24.08, (-.32, -.279, 1.145), (23, 29, 56)),
        (24.68, (-.316, -.271, 1.113), (15, 32, 55)),
        (25.82, (-.247, -.224, .969), (-5, 34, 55)),
        (26.44, (-.243, -.251, 1.071), (13, 37, 54)),
        (26.89, (-.239, -.265, 1.205), (39, 41, 41)),
        (27.18, (-.246, -.285, 1.24), (45, 43, 35)),
        (28.48, (-.246, -.285, 1.24), (45, 43, 35)),
        (28.99, (-.228, -.268, 1.187), (39, 40, 44)),
        (29.46, (-.213, -.245, 1.008), (1, 36, 57)),
        (30.18, (-.246, -.108, .801), (-66, 13, 32)),
        (37, (-.251, -.133, .824), (-60, 18, 37)),
        (43, (-.257, -.149, .845), (-51, 22, 42)),
        (45, (-.236, -.105, .8), (-67, 13, 31)),
    ],
    ("ayah", "L"): [
        (0, (.242, -.091, .805), (-70, -9, -31)),
        (18, (.237, -.141, .82), (-62, -14, -39)),
        (18.66, (.256, .018, .787), (-83, -9, -21)),
        (19.42, (.252, -.165, .837), (-54, -17, -40)),
        (20.18, (.242, .008, .795), (-81, -7, -21)),
        (20.9, (.249, -.136, .819), (-63, -15, -37)),
        (21.54, (.24, -.087, .801), (-70, -11, -29)),
        (23.75, (.252, -.157, .845), (-52, -19, -42)),
        (25.36, (.235, -.09, .797), (-71, -12, -30)),
        (28.28, (.251, -.128, .816), (-61, -17, -40)),
        (31.13, (.236, -.083, .802), (-72, -10, -30)),
        (42.8, (.271, -.154, .858), (-46, -20, -41)),
        (44.9, (.243, -.103, .804), (-70, -12, -31)),
    ],
}

# Local elbow guides keep the forearms bent below the wrists.
POLES = {
    ("nara", "R"): (-.32, .09, .31), ("nara", "L"): (.36, .065, .42),
    ("ibu", "R"): (-.41, .19, .56), ("ibu", "L"): (.46, .14, .52),
    ("ayah", "R"): (-.43, .03, .48), ("ayah", "L"): (.41, .18, .52),
}

# Pose name and blend strength. A relaxed hand retains different curl on each digit.
FINGERS = {
    ("nara", "R"): [
        (0, "Tunjuk", .73), (3.98, "Tunjuk", .75), (4.6, "Rileks", 1),
        (6.85, "Rileks", 1), (7.82, "Terbuka", .74), (8.45, "Rileks", .82),
        (9.32, "Terbuka", .82), (10.57, "Rileks", 1), (15.62, "Rileks", 1),
        (16.47, "Terbuka", .88), (17.15, "Terbuka", .6), (17.98, "Rileks", 1),
        (20.61, "Genggam", .14), (25.33, "Rileks", 1), (26.4, "Genggam", .24),
        (29.6, "Rileks", 1), (39.2, "Genggam", .24), (40.19, "Tunjuk", .72),
        (42.42, "Tunjuk", .72), (43.19, "Terbuka", .46), (44.32, "Rileks", 1),
        (45.81, "Terbuka", .76), (47.08, "Rileks", 1), (49.28, "Tunjuk", .86),
        (49.99, "Tunjuk", .72), (51.16, "Rileks", 1)],
    ("nara", "L"): [
        (7.8, "Rileks", 1), (9.24, "Terbuka", .5), (10.8, "Rileks", 1),
        (15.87, "Rileks", 1), (16.63, "Terbuka", .77), (18.2, "Rileks", 1),
        (25.14, "Rileks", 1), (25.76, "Genggam", .53), (26.18, "Janji", .91),
        (27.12, "Janji", .91), (27.4, "Kait", .93), (28.41, "Kait", .93),
        (28.73, "Janji", .82), (29.75, "Rileks", 1),
        (39, "Rileks", 1), (41.65, "Terbuka", .44), (43.8, "Rileks", 1)],
    ("ibu", "L"): [
        (9.71, "Rileks", 1), (10.79, "Terbuka", .64), (11.44, "Rileks", .8),
        (12.31, "Terbuka", .81), (13.71, "Rileks", 1), (15.32, "Terbuka", .86),
        (16.88, "Rileks", 1), (17.96, "Terbuka", .47), (19.78, "Rileks", 1),
        (27.84, "Genggam", .13), (32.27, "Rileks", 1), (42.6, "Terbuka", .52),
        (44.6, "Rileks", 1)],
    ("ibu", "R"): [(9.7, "Rileks", 1), (11.3, "Genggam", .18), (13.8, "Rileks", 1),
                   (15.06, "Terbuka", .63), (17.16, "Rileks", 1),
                   (28.7, "Genggam", .1), (31.2, "Rileks", 1)],
    ("ayah", "R"): [
        (18, "Genggam", .29), (21.47, "Rileks", 1), (22.47, "Terbuka", .65),
        (23.41, "Rileks", 1), (24.25, "Terbuka", .77), (25.93, "Rileks", 1),
        (26.55, "Genggam", .53), (26.94, "Janji", .9), (27.14, "Janji", .9),
        (27.45, "Kait", .92), (28.36, "Kait", .91), (28.69, "Janji", .8),
        (29.54, "Rileks", 1), (33.21, "Genggam", .15), (40, "Rileks", 1)],
    ("ayah", "L"): [(18.1, "Genggam", .23), (20.7, "Rileks", 1),
                    (24.2, "Terbuka", .43), (25.8, "Rileks", 1),
                    (27.9, "Genggam", .17), (30.2, "Rileks", 1)],
}


def target_location(bone, target):
    rest = bone.bone
    return rest.matrix_local.to_3x3().transposed() @ (Vector(target) - rest.head_local)


def pose_hands(arms, fps):
    presets = {}
    for name in ("Tunjuk", "Terbuka", "Rileks", "Genggam"):
        action = bpy.data.actions["Jari • " + name]
        presets[name] = {fc.data_path.split('"')[1]: fc.evaluate(1) for fc in action.fcurves}

    for (key, side), poses in HANDS.items():
        bones = arms[key].pose.bones
        pole = bones["elbow_pole." + side]
        pole.location = target_location(pole, POLES[key, side])
        if key == "nara":
            # The elbows flare a little to make room for the bank.
            sign = 1 if side == "L" else -1
            for t in (0, 30.25, 38.75):
                dest = (sign * .41, .095, .51) if t == 30.25 else POLES[key, side]
                pole.location = target_location(pole, dest)
                pole.keyframe_insert("location", frame=1 + round(t * fps))
            for fc in arms[key].animation_data.action.fcurves:
                if fc.data_path == pole.path_from_id("location"):
                    for point in fc.keyframe_points:
                        point.interpolation = "CONSTANT"
        wrist = bones["hand_IK." + side]
        for t, xyz, angles in poses:
            wrist.location = target_location(wrist, xyz)
            wrist.keyframe_insert("location", frame=1 + round(t * fps))
            wrist.rotation_euler = tuple(map(math.radians, angles))
            delay = 0 if t in (30.25, 38.75) else .07
            wrist.keyframe_insert("rotation_euler", frame=1 + round((t + delay) * fps))

        curls = list(FINGERS[key, side])
        if key == "nara":
            delay = .09 if side == "L" else 0
            curls.extend([(30.3, "Rileks", 1), (30.94 + delay, "Terbuka", .87),
                          (31.55 + delay, "Pegang", .73), (36.32 + delay, "Pegang", .73),
                          (36.71 + delay, "Terbuka", .63), (37.52, "Rileks", 1)])
        for name, relaxed in presets["Rileks"].items():
            if not name.endswith("." + side):
                continue
            digit, joint, _ = name.split(".")
            # Fingertips trail the knuckles. The little finger folds first.
            lag = ("Little", "Ring", "Middle", "Index", "Thumb").index(digit) * .022
            lag += .038 if joint == "02" else 0
            for t, pose, strength in sorted(curls):
                grip = pose in ("Janji", "Kait", "Pegang")
                angle = presets["Genggam" if grip else pose][name]
                if pose == "Pegang":
                    value = angle * (.49 if digit == "Thumb" else strength)
                elif pose in ("Janji", "Kait") and digit == "Little":
                    value = math.radians(26 if pose == "Kait" and joint == "02" else 1)
                else:
                    value = relaxed + (angle - relaxed) * strength
                finger = bones[name]
                finger.rotation_euler.x = value
                finger.keyframe_insert("rotation_euler", index=0, frame=1 + round((t + lag) * fps))


def move_bank(cel, nara, t, frame, track):
    """Drive both wrists from the same moving cylinder during the two shakes."""
    lift = track([(31.74, 0), (32.44, .12), (32.77, .11), (35.55, .108),
                  (36.17, .004), (36.28, 0)], t)
    shake = 0
    for start, duration, cycles, amplitude in ((32.72, 1.23, 3, .105), (34.32, 1.12, 2.5, .082)):
        u = (t - start) / duration
        if 0 < u < 1:
            shake = amplitude * math.sin(math.tau * cycles * u) * math.sin(math.pi * u)
    cel.location = (-.25 + -.042 * shake, -.115 + .035 * lift, .78 + lift + .19 * shake)
    cel.rotation_euler = (.24 * lift, shake, -.32 * shake)
    cel.keyframe_insert("rotation_euler", frame=frame)
    cel.keyframe_insert("location", frame=frame)
    if not 30.25 <= t < 38.75:
        return
    for side, sign in (("R", -1), ("L", 1)):
        u = t - (.09 if side == "L" else 0)
        spread, depth, height = track([
            (30.25, (.195, .193, .172)), (30.91, (.168, .102, .158)),
            (31.45, (.12, .031, .165)), (36.48, (.12, .031, .165)),
            (36.95, (.159, .108, .161)), (37.6, (.172, .174, .17)),
            (38.75, (.158, .178, .154))], u)
        # Roll the palms in on pickup, then allow space as the elbows bend.
        grip = track([(31, 0), (31.53, 1), (36.45, 1), (36.91, 0)], u)
        spread += grip * (.003 * min(1, lift / .105) - sign * .018 * shake)
        world = cel.location + cel.rotation_euler.to_matrix() @ Vector((sign * spread, depth, height))
        local = nara.rotation_euler.to_matrix().transposed() @ (world - nara.location) / nara.scale.x
        pb = nara.pose.bones["hand_IK." + side]
        pb.location = target_location(pb, local)
        pb.keyframe_insert("location", frame=frame)
        pitch = track([(30.25, -39), (31.44, -20), (32.49, -5), (35.55, -5), (36.3, -20), (37.45, -34)], u)
        roll = track([(30.25, -23), (31.4, 0), (36.48, 0), (37.45, -26)], u)
        pb.rotation_euler = (math.radians(pitch), sign * math.radians(roll) + shake * .55, -sign * 1.133)
        pb.keyframe_insert("rotation_euler", frame=frame)


def pin_contacts(arms, scene, fps):
    """Correct for the evaluated IK, wrist limits and breathing at contact."""
    def pin(rig, side, finger, point, weight):
        bones = rig.pose.bones
        tip = bones[finger + ".02." + side]
        wrist = bones["hand_IK." + side]
        start = base[rig, side, scene.frame_current]
        wrist.location = start
        bpy.context.view_layer.update()
        goal = rig.matrix_world.inverted() @ Vector(point)
        for _ in range(3):
            contact = tip.tail if finger == "Index" else tip.head.lerp(tip.tail, .45)
            wrist.location += wrist.bone.matrix_local.to_3x3().transposed() @ (goal - contact)
            bpy.context.view_layer.update()
        wrist.location = start.lerp(wrist.location, weight)
        wrist.keyframe_insert("location", frame=scene.frame_current)

    # Cache the uncorrected reach before inserting dense contact keys. Otherwise
    # each new key shifts the next interpolated pose and shortens the release.
    for start, end, ease in ((0, 4.53, .62), (26.72, 28.97, .45), (40.2, 42.92, .60)):
        frames = range(1 + round(start * fps), 2 + round(end * fps))
        base = {}
        for rig, side in ((arms["nara"], "L"), (arms["nara"], "R"), (arms["ayah"], "R")):
            path = rig.pose.bones["hand_IK." + side].path_from_id("location")
            curves = [rig.animation_data.action.fcurves.find(path, index=i) for i in range(3)]
            for frame in frames:
                base[rig, side, frame] = Vector([c.evaluate(frame) for c in curves])
        for frame in frames:
            t = (frame - 1) / fps
            scene.frame_set(frame)
            u = max(0, min(1, (t - start) / ease, (end - t) / ease))
            weight = u * u * (3 - 2 * u)
            if t < 5:
                progress = max(0, min(1, (t - .55) / 3.15))
                angle = math.tau * progress * progress * (3 - 2 * progress)
                pin(arms["nara"], "R", "Index", (-.12 + .071 * math.cos(angle),
                    1.666, 1.28 - .071 * math.sin(angle)), weight)
            elif t < 30:
                rise = .018 * math.sin(math.pi * (t - 27.18) / 1.32)
                pin(arms["nara"], "L", "Little", (.486, 1.065, 1.225 + rise), weight)
                pin(arms["ayah"], "R", "Little", (.49, 1.056, 1.227 + rise), weight)
            else:
                depth = min(1, max(0, (41.61 - t) / .83))
                pin(arms["nara"], "R", "Index", (-.12, 1.642 - .108 * depth**2,
                    1.435 - .031 * depth**2), weight)
