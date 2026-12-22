"""Original score and kitchen sounds for the 60s Episode 1 cut.

Offline, deterministic synthesis with NumPy and SciPy. Keep music and practical
sounds separate so their balance can be changed independently of the voices.
"""
import math
import wave

import numpy as np
from scipy import signal

import foley
from performance import LINES

RATE = 24000
TAU = 2 * math.pi
BEAT = 60 / 108
BARS = [
    'D', 'G6', 'D', 'A', 'Bm', 'G', 'Em', 'A7',    # Calendar and question
    'D', 'Fsm', 'G', 'A',                           # Ayah's promise
    'D', 'Bm', 'Em', 'A7', 'G', 'A',                 # Coin
    'D', 'G6', 'Em', 'A7', 'D', 'Bm', 'G6', 'D',     # Star and tag
]
# Bass and close voicings for four plucked strings, from low to high.
CHORDS = {
    'D': (38, 57, 62, 66, 69), 'G': (43, 59, 62, 67, 71),
    'G6': (43, 59, 62, 64, 67), 'A': (45, 57, 61, 64, 69),
    'A7': (45, 57, 61, 64, 67), 'Em': (40, 59, 64, 67, 71),
    'Fsm': (42, 57, 61, 66, 69), 'Bm': (35, 59, 62, 66, 71),
}

# Call and response. Times are eighth notes from each downbeat. Leave space
# around the promise, the coin, and the setup of the joke.
MELODY = {
    0: [(0,74),(1,78),(3,81),(6,78)], 1: [(0,76),(2,74),(5,71)],
    2: [(0,69),(3,74),(4,78)], 3: [(2,76),(4,73),(6,69)],
    5: [(3,71),(4,74),(6,79)], 6: [(0,76),(4,71),(7,74)],
    7: [(0,73),(3,71),(5,69)], 8: [(0,74),(1,78),(3,81),(5,83),(6,81)],
    9: [(0,78),(3,76),(6,73)], 10: [(1,74),(3,71),(6,67)],
    11: [(0,69),(4,73),(6,76)], 12: [(0,78),(2,74),(5,69)],
    13: [(0,71),(2,74)], 15: [(4,73),(6,76)],
    16: [(0,79),(3,78),(4,74),(7,71)], 17: [(0,69),(4,73),(6,76)],
    18: [(0,81),(1,78),(3,74),(6,78)], 19: [(0,79),(2,76),(6,71)],
    20: [(0,76),(3,74),(6,71)], 22: [(0,74),(1,78),(2,81),(4,86),(7,81)],
    23: [(0,83),(2,81),(3,78),(6,74)], 24: [(0,71),(2,74),(4,76),(6,79)],
    25: [(0,78),(2,76),(4,74)],
}


def clock(duration):
    return np.arange(round(RATE * duration)) / RATE


def add(track, at, samples, pan=0):
    i = round(at * RATE)
    samples = samples[:max(0, len(track) - i)]
    track[i:i+len(samples), 0] += math.sqrt(1-pan) * samples
    track[i:i+len(samples), 1] += math.sqrt(1+pan) * samples


def filtered(noise, low, high):
    sos = signal.butter(2, [low, high], btype='bandpass', fs=RATE, output='sos')
    return signal.sosfilt(sos, noise)


def space(track, rng, wet, seconds):
    # Small early reflections followed by a short diffuse, high-damped tail.
    t = clock(seconds)
    for channel in (0,1):
        ir = filtered(rng.standard_normal(len(t)), 230, 5800) * np.exp(-6.9*t/seconds)
        ir[t < .014] = 0
        ir *= wet / np.linalg.norm(ir)
        track[:,channel] += signal.oaconvolve(track[:,channel], ir)[:len(track)]


def pluck(note, seconds, rng, bass=False):
    freq = 440 * 2 ** ((note-69 + rng.normal(0, .025))/12)
    t = clock(seconds)
    pos = rng.uniform(.17, .27)
    env = (.29 if bass else .19) * min(seconds/.49, 1)
    phase = TAU * freq * (t - .00032 * np.exp(-t*50))
    sound = np.zeros_like(t)
    for n in range(1, 9 if bass else 12):
        if n * freq > 9600:
            break
        weight = math.sin(n*math.pi*pos) / (n ** (1.3 if bass else 1.12))
        mode = phase * n * (1 + n*n*.000022)
        sound += weight * np.sin(mode) * np.exp(-t * (1+.21*n)/env)
    # A short pick sound gives different upstrokes and downstrokes.
    sound += filtered(rng.standard_normal(len(t)), 950, 5400)*.086*np.exp(-t*165)
    return sound*(1-np.exp(-t*800))*np.minimum(1,(seconds-t)*45)


def mallet(note, rng, bell=False):
    f = 440 * 2 ** ((note - 69) / 12)
    t = clock(1.42 if bell else .81)
    decay = .37 if bell else .176
    tone = sum(g*np.sin(TAU*f*ratio*t)*np.exp(-t*fall/decay)
               for ratio,g,fall in [(1,.8,1), (2.01,.13,2), (3.98,.17,3.2), (6.17,.08,5)])
    tone += .068*rng.normal(size=t.size)*np.exp(-245*t)
    return tone*(1-np.exp(-550*t))*np.minimum(1,(t[-1]-t)*32)


def percussion(track, at, level, rng, kind):
    t = clock(.17)
    noise = rng.standard_normal(len(t))
    if kind == 'brush':
        sound = filtered(noise, 5500, 9850)*np.exp(-t*37)*(1-np.exp(-t*340))
    elif kind == 'rim':
        sound = (np.sin(TAU*517*t)+.53*np.sin(TAU*1160*t)+noise*.55)*np.exp(-t*84)
    else:
        sound = (np.sin(TAU*(69*t - .72*np.exp(-t*80)))+.3*noise*np.exp(-t*280))*np.exp(-t*26)
    add(track,at,level*sound*(1-np.exp(-t*1800)),.29 if kind=='brush' else -.08)


def score(duration):
    rng = np.random.default_rng(4701)
    track = np.zeros((round(RATE * duration),2))
    for bar, name in enumerate(BARS):
        at = 2 + bar * 4 * BEAT
        bass, *strings = CHORDS[name]
        space_for_coin = bar in (13,14,15)
        # A short break gives Nara the floor for the punch line.
        if bar == 21:
            add(track,at,.48*pluck(45,.32,rng,True))
            continue
        downbeats = [(0,1.),(1.53,.44),(2,.78),(2.54,.48),(3.5,.61)]
        if bar in (0,1,6,10,11,18,20,24):
            downbeats = [(0,.95),(1.5,.61),(2.5,.78),(3.54,.38)]
        if space_for_coin:
            downbeats = [(0,.72),(2,.48)]
        if bar == 25:
            downbeats = [(0, .74), (2, 1.16)]
        for beat, power in downbeats:
            rising = beat%1 > .25
            order = strings[::-1][:3] if rising else strings
            for k, note in enumerate(order):
                offset = beat*BEAT + k*rng.uniform(.008,.014)
                sample = pluck(note,.21 if rising else (.95 if bar==25 else .59),rng)
                add(track, at+offset, sample*power*rng.uniform(.135,.172), -.23+.035*k)
        for beat, n, amp in [(0,bass,.41),(2, bass if bar==25 else bass+7,.28)]:
            add(track, at+beat*BEAT, amp*pluck(n,.76,rng,True))
        if bar >= 2 and not space_for_coin and bar != 25:
            for j in range(8):
                delay = (.04 if j%2 else .01)*BEAT+rng.normal(0,.005)
                percussion(track, at+j*BEAT/2+delay, .054 if j%2 else .033, rng,'brush')
            for j in (1,3):
                percussion(track, at+j*BEAT+rng.uniform(.008,.022), .047, rng,'rim')
            for j in (0,2):
                percussion(track, at+j*BEAT, .122, rng,'kick')
        for eighth,note in MELODY.get(bar, []):
            delay = eighth*BEAT/2 + (.022 if eighth%2 else 0)
            ring = bar in (0,8,18,22,25) and eighth in (0,4)
            amp = rng.uniform(.19,.23) * (1.15 if ring else 1)
            add(track, at+delay, amp*mallet(note,rng,ring), .17)
    space(track,rng,.22,.69)
    t = clock(duration)
    # Continuous gain rides over phrases, not individual syllables.
    gain = np.ones(len(t))
    for line in LINES:
        a, b = line.beat/100, (line.onsets[-1]+line.offset)/100
        low = .43 if line.speaker=='Narrator' else .5
        start, end = int(max(0,a-.26)*RATE), int((b+.45)*RATE)
        phrase = np.interp(t[start:end],[a-.26,a-.036,b+.055,b+.45],[1,low,low,1])
        gain[start:end] = np.minimum(gain[start:end],phrase)
    gain *= np.interp(t,[2,2.11,27.02,27.4,28.02,28.62,31.6,31.96,35.25,35.8,49,50.1,50.92,56.5,57,59.5,60],
                     [0,1,1,.5,.56,1,1,.2,.3,1,1,1,.8,.8,.83,.83,0])
    track *= gain[:,None]
    # Nominal music level. The final combined soundtrack is loudness-normalized.
    return track * (.021 / np.sqrt(np.mean(track**2)))


def kitchen(duration):
    rng = np.random.default_rng(1802)
    t = clock(duration)
    track = np.zeros((len(t),2))
    for c in (0,1):
        air = filtered(rng.standard_normal(len(t)),70,1800)
        track[:,c] = .0034*air + .00165*np.sin(TAU*99.8*t+.3*c)
    # Stove on the left. Bubbles rise in pitch as they break at the surface.
    simmer = filtered(rng.standard_normal(len(t)),1200,7400)
    gain = np.interp(t, [2,5,7,11,17,21,28,31,36,39,42,48,51,54,59],
                     [.3,.28,1,.85,1,.42,.21,.77,.71,.33,.28,.86,.72,.41,.23])
    add(track,0, .0041*gain*simmer,-.6)
    for at in rng.uniform(2.03,59.6,550):
        u = clock(rng.uniform(.024,.074))
        wavelet = np.sin(TAU*rng.uniform(360,1290)*(u+6*u*u))
        wavelet *= (1-np.exp(-u*1400))*np.exp(-u*110)
        add(track,at, rng.uniform(.003,.023)*gain[int(at*RATE)]*wavelet, -.58)
    # Small spoon and cup sounds, with a fainter secondary contact.
    for at, strength in [(6.81,.035),(10.57,.022),(13.96,.036),(16.37,.019),
                         (21.31,.018),(30.51,.03),(38.59,.025),(44.75,.024),(48.74,.039),(52.26,.026)]:
        for delay, amp in [(0,1),(rng.uniform(.086,.164),.43)]:
            u = clock(.34)
            tap = sum(a*np.sin(TAU*f*u)*np.exp(-u/d) for a,f,d in
                      [(.55,816,.03),(.8,1547,.071),(.36,3023,.04),(.16,4885,.042)])
            tap += rng.normal(size=len(u))*np.exp(-u*262)
            add(track,at+delay, strength*amp*tap, -.4)
    # Soft footsteps follow Ayah's entrance.
    for i in range(6):
        u = clock(.23)
        knock = np.sin(TAU*(121*u-.24*np.exp(-60*u))) * np.exp(-u*25)
        scuff = filtered(rng.normal(size=len(u)),220,1500)*np.exp(-u*16)
        add(track,18.43+i*.402,.045*(knock+.91*scuff),.63-.065*i)
    u = clock(1.72)
    pencil = filtered(rng.standard_normal(len(u)),1050,4250)
    add(track,2,.011*pencil*np.sin(math.pi*u/1.72)*(.75+.25*np.cos(TAU*2.3*u)),.08)
    add(track,foley.START,np.frombuffer(foley.prop_sounds(),'<i2')/32768.,.02)
    space(track,rng,.14,.33)
    track *= np.interp(t, [2,2.16,59.38,60],[0,1,1,0])[:,None]
    return track


def render_stems(directory, duration):
    paths = []
    for name, render in [('music',score),('kitchen',kitchen)]:
        path = directory / f"{name}.wav"
        audio = render(duration)
        with wave.open(str(path), 'wb') as stream:
            stream.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
            stream.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
        paths.append(path)
    return paths
