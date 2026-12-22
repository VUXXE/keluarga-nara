"""Local mono effects for the coin, clay bank and sticker in Episode 1."""
from array import array
import math
import random
import sys

RATE = 24000
START = 31  # seconds on the Blender timeline


def prop_sounds():
    """Return 16-bit little-endian PCM for the insert and the sticker press."""
    sound = [0.] * (12 * RATE)
    rng = random.Random(47)

    def tap(at, level, modes):
        # Each impact excites a different mix of the object's resonances.
        start = round((at - START) * RATE)
        for hz, weight, decay in modes:
            step = math.tau * hz * rng.uniform(.976, 1.024) / RATE
            amplitude = level * weight * rng.uniform(.66, 1.21)
            damping = math.exp(-1 / (decay * RATE))
            for n in range(round(6 * decay * RATE)):
                sound[start + n] += amplitude * math.sin(step * n)
                amplitude *= damping

    def brush(at, level, duration):
        start, count = round((at - START) * RATE), round(duration * RATE)
        fast = slow = 0.
        for n in range(count):
            white = rng.uniform(-1, 1)
            fast += .65 * (white - fast)
            slow += .14 * (white - slow)
            sound[start + n] += level * math.sin(math.pi * n / count) * (fast - slow)

    clay = [(343, .37, .012), (607, .41, .009), (862, .23, .010),
            (1350, .24, .007), (1432, .14, .009), (1815, .18, .006), (2852, .11, .008)]
    metal = [(2184, .12, .013), (2726, .17, .018), (3274, .22, .023), (3815, .13, .021),
             (4300, .1, .015), (5614, .19, .012), (6202, .13, .014), (7850, .11, .011)]
    wood = [(168, .7, .045), (321, .37, .021), (724, .19, .012)]

    def clink(at, level):
        # Loose change rarely hits the side all at once.
        brush(at - .043, level * .078, .054)
        for weight in (1, .58, .37, .24):
            strength = level * weight
            tap(at, strength * rng.uniform(.48, .84), clay)
            tap(at + .001, strength * rng.uniform(.57, 1.24), metal)
            brush(at, strength * 1.3, rng.uniform(.004, .009))
            at += rng.uniform(.011, .053) * weight ** .25

    brush(31.946, .022, .062)
    tap(31.96, .059, metal)
    clink(32.095, .134)
    clink(32.174, .046)
    # Reversals of the two shakes in hand_animation.move_bank, then the set-down.
    for at, level in [(32.88, .056), (33.07, .095), (33.26, .14), (33.46, .133),
                      (33.66, .098), (33.84, .048), (34.48, .059), (34.7, .11),
                      (34.92, .117), (35.14, .079), (35.32, .041)]:
        clink(at + rng.uniform(-.023, .018), level * .79)
    tap(36.18, .12, wood)
    brush(36.172, .036, .032)
    clink(36.207, .063)
    brush(41.56, .027, .126)
    tap(41.66, .044, wood)
    brush(41.77, .016, .19)

    # Short, damped kitchen reflections.
    for delay, gain in ((.013, .18), (.021, -.12), (.039, .08), (.066, .05)):
        samples = round(delay * RATE)
        for i in range(samples, len(sound)):
            sound[i] += gain * sound[i - samples]
    pcm = array("h", (round(max(-1, min(1, x)) * 32767) for x in sound))
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm.tobytes()
