#!/usr/bin/env python3
"""Assemble Ep.1 sample: split VO hits into lines, place at beats,
loudness-normalize, burn ASS captions, vignette+grain, mux with frames.

VO splits (silencedetect on the 2 batched hits):
 hit1 (Nara+Ibu): lines at 0 / 3.0 / 6.6 / 10.1 / 11.4 / 13.75
 hit2 (Narrator+Ayah): lines at 0 / 6.7 / 10.5 / 12.25
Placement beats match build_ep1_sample.py VO table.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(HERE, "vo")
FRAMES = os.environ.get("EP1_FRAMES", os.path.join(HERE, "frames"))
OUT = os.environ.get("EP1_OUT",
                     os.path.expanduser("~/workspace/ramadan-mini-series/ep1-sample.mp4"))
FPS = 24

# (hit file, src_start, src_end, dest_start)
LINES = [
    ("hit2_narrator_ayah.wav", 0.0, 6.55, 0.4),    # narrator hook
    ("hit1_nara_ibu.wav", 0.0, 2.95, 7.0),         # Nara Q
    ("hit1_nara_ibu.wav", 2.95, 6.55, 10.2),       # Ibu tamu istimewa
    ("hit1_nara_ibu.wav", 6.55, 10.05, 13.8),      # Nara rumah bersih
    ("hit1_nara_ibu.wav", 10.05, 11.35, 17.1),     # Ibu hati bersih
    ("hit2_narrator_ayah.wav", 6.55, 10.45, 21.6),  # Ayah janji tarawih
    ("hit1_nara_ibu.wav", 11.35, 13.70, 25.1),     # Nara janji kelingking?
    ("hit2_narrator_ayah.wav", 10.45, 12.20, 27.4),  # Ayah janji kelingking
    ("hit1_nara_ibu.wav", 13.70, 16.40, 36.6),     # Nara bisik
    ("hit2_narrator_ayah.wav", 12.20, 20.60, 45.0),  # narrator reflection
]

ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narrator,Noto Sans,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,120,1
Style: Dialogue,Noto Sans,46,&H0000E8FF,&H0000E8FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,120,1
Style: BigHook,Noto Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,8,30,30,180,1
Style: Ending,Noto Sans,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,1,5,50,50,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

# (start, end, style, text) — text verbatim from scripts-47.md / narrator-format.md
CAPTIONS = [
    (0.2, 5.2, "BigHook", "47 hari lagi…"),
    (0.4, 6.6, "Narrator", "47 hari sebelum Ramadan, aku mulai hitung\\Nmundur di kalender dapur Ibu."),
    (7.0, 9.8, "Dialogue", "NARA: Bu, kenapa sih semua orang\\Nnunggu Ramadan?"),
    (10.2, 13.4, "Dialogue", "IBU: Karena Ramadan itu tamu istimewa.\\NKalau tamu istimewa mau datang,\\Nkita siapin apa?"),
    (13.8, 16.7, "Dialogue", "NARA: …rumah yang bersih?"),
    (17.1, 18.6, "Dialogue", "IBU: Dan hati yang bersih."),
    (21.6, 24.7, "Dialogue", "AYAH: Tahun ini Ayah janji.\\NTarawih, kita bareng terus."),
    (25.1, 27.0, "Dialogue", "NARA: Janji kelingking?"),
    (27.4, 28.8, "Dialogue", "AYAH: Janji kelingking."),
    (36.6, 39.0, "Dialogue", "NARA: Aku juga mau siap-siap."),
    (45.0, 52.8, "Narrator", "Waktu itu aku belum tahu, janji kelingking\\NAyah bakal diuji berkali-kali."),
    (53.2, 60.0, "Ending", "Keluarga Nara mulai hitung mundur 🌙\\NDi rumah kalian, apa yang paling ditunggu?\\N\\NBesok Ep.2: Celengan Tabung"),
]


def ts(sec):
    h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def run(cmd):
    print("+", " ".join(cmd[:6]), "...")
    subprocess.run(cmd, check=True)


def main():
    # ---- audio track: place line segments on 60s timeline
    inputs, filters = [], []
    for i, (hit, a, b, dest) in enumerate(LINES):
        inputs += ["-i", os.path.join(VO_DIR, hit)]
        delay = int(dest * 1000)
        filters.append(
            f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
            f"adelay={delay}|{delay}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(LINES)))
    filters.append(
        f"{mix}amix=inputs={len(LINES)}:duration=longest:normalize=0,"
        f"apad=whole_dur=60,loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    audio = os.path.join(HERE, "ep1-audio.wav")
    run(["ffmpeg", "-y", "-v", "error", *inputs,
         "-filter_complex", ";".join(filters),
         "-map", "[aout]", "-t", "60", audio])

    # ---- captions
    ass = os.path.join(HERE, "ep1-captions.ass")
    with open(ass, "w") as f:
        f.write(ASS_HEAD)
        for a, b, style, text in CAPTIONS:
            f.write(f"Dialogue: 0,{ts(a)},{ts(b)},{style},,0,0,0,,{text}\n")

    # ---- video: frames + vignette/grain + captions + audio
    vf = (f"vignette=angle=0.42,noise=alls=5:allf=t,"
          f"ass={ass},format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error",
         "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f_%04d.png"),
         "-i", audio,
         "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-c:a", "aac", "-b:a", "160k", "-t", "60",
         "-movflags", "+faststart", OUT])
    print("done:", OUT)


if __name__ == "__main__":
    sys.exit(main())
