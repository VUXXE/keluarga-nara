#!/usr/bin/env python3
"""Assemble Episode 1 from 24 fps Eevee frames and three batched VO takes.

Run with --captions-only to export ASS + SRT without rendering, or --audio-only
to prepare the mix as well. EP1_OUT and EP1_FRAMES override the MP4 and frame paths.
"""
import argparse
import os
from pathlib import Path
import subprocess

from performance import VO, TAKES, LINES, captions
from soundtrack import render_stems

HERE = Path(__file__).resolve().parent
FRAMES = Path(os.environ.get("EP1_FRAMES", HERE / "frames")).expanduser().resolve()
OUT = Path(os.environ.get("EP1_OUT", Path.home() / "Videos/Keluarga-Nara-Ep1/v3/Keluarga-Nara-Ep1-v3.mp4")).expanduser().resolve()
ASS = HERE / "ep1-captions.ass"
SRT = HERE / "ep1-captions.srt"
FPS, FRAME_COUNT = 24, 1440
DURATION = FRAME_COUNT / FPS


def timecode(cs, srt=False):
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, frac = divmod(rem, 100)
    if srt:
        return f"{h:02}:{m:02}:{s:02},{frac:02}0"
    return f"{h}:{m:02}:{s:02}.{frac:02}"


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narrator,Noto Sans,90,&H00FFFFFF,&H00FFFFFF,&H00192734,&H68121B26,-1,0,0,0,100,100,0,0,1,5,3,5,0,0,0,1
Style: Dialogue,Noto Sans,90,&H006EE2FF,&H006EE2FF,&H00192734,&H68121B26,-1,0,0,0,100,100,0,0,1,5,3,5,0,0,0,1
Style: Speaker,Noto Sans,44,&H00EBF7FF,&H00FFFFFF,&H00192734,&H68121B26,-1,0,0,0,100,100,3,0,1,3,1,5,0,0,0,1
Style: BigHook,Noto Serif,105,&H00EBF7FF,&H00FFFFFF,&H001B2B35,&H72111E2A,-1,0,0,0,100,100,0,0,1,5,4,5,0,0,0,1
Style: Ending,Noto Sans,50,&H00F0F9FF,&H00FFFFFF,&H00192734,&H68121B26,-1,0,0,0,100,100,0,0,1,3,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def write_captions():
    cues = captions()
    events = []
    subtitles = []

    def event(a, b, style, speaker, tags, text):
        events.append((a, f"Dialogue: 0,{timecode(a)},{timecode(b)},{style},{speaker},0,0,0,,"
                          f"{{{tags}}}{text}\n"))

    # Bookend graphics occupy the illustration, leaving the date and gestures visible.
    event(10, 200, "BigHook", "", r"\pos(360,204)\fad(150,100)",
          r"{\1c&H6EE2FF&}47{\1c&HEBF7FF&} hari lagi…")
    for line in LINES:
        a, b = line.beat, line.offset + line.onsets[-1]
        speaker = line.speaker
        if speaker != "Narrator":
            event(a, b, "Speaker", speaker, r"\pos(360,924)\fad(50,50)", speaker.upper())
    for i, (a, b, speaker, word) in enumerate(cues, 1):
        style = "Narrator" if speaker == "Narrator" else "Dialogue"
        event(a, b, style, speaker, r"\pos(360,996)", word)
        subtitles.append(f"{i}\n{timecode(a, True)} --> {timecode(b, True)}\n{word}\n")
    end = round(DURATION * 100)
    event(5665, end, "BigHook", "", r"\pos(360,154)\fs83\fad(240,240)",
          r"{\1c&H6EE2FF&}47 hari lagi")
    event(5665, end, "Ending", "", r"\pos(335,231)\fs61\fad(240,240)", "menuju Ramadan")
    # Draw the scripted crescent so libass does not depend on a color emoji font.
    event(5665, end, "Ending", "", r"\an7\pos(538,208)\fad(240,240)\1c&H6EE2FF&\p1",
          "m 14 0 b -9 8 -3 43 21 43 b 31 43 39 37 42 30 b 20 39 4 19 14 0")
    event(5695, end, "Ending", "", r"\pos(360,959)\fs62\fad(220,240)",
          r"Keluarga Nara\Nmulai hitung mundur")
    ASS.write_text(ASS_HEAD + "".join(s for _, s in sorted(events)), encoding="utf-8")
    SRT.write_text("\n".join(subtitles), encoding="utf-8")
    print(f"Wrote {len(cues)} word cues to {ASS} and {SRT}")


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", *args], cwd=HERE, check=True)


def mix_audio(path):
    stems = path.parent / "Audio"
    stems.mkdir(exist_ok=True)
    voices = stems / "voices.wav"
    inputs = []
    for name in TAKES:
        inputs.extend(["-i", VO / name])
    filters = []
    for i, line in enumerate(LINES):
        start, end = line.cut
        delay = (start + line.offset) * 10
        pitch = f"rubberband=pitch={line.pitch}:pitchq=quality," if line.pitch != 1 else ""
        filters.append(
            f"[{line.take - 1}:a]atrim={start / 100}:{end / 100},asetpts=PTS-STARTPTS,"
            f"{pitch}afade=t=in:d=0.003,afade=t=out:st={(end-start)/100-.014:.3f}:d=0.014,"
            f"volume={line.gain}dB,adelay={delay}:all=1[a{i}]")
    sources = "".join(f"[a{i}]" for i in range(len(LINES)))
    filters.append(
        f"{sources}amix=inputs={len(LINES)}:duration=longest:normalize=0,"
        f"apad=whole_dur={DURATION},loudnorm=I=-17:TP=-2:LRA=9,aresample=48000[voice]")
    ffmpeg(*inputs, "-filter_complex", ";".join(filters), "-map", "[voice]",
           "-t", str(DURATION), "-c:a", "pcm_s16le", voices)
    music, kitchen = render_stems(stems, DURATION)
    ffmpeg("-i", voices, "-i", music, "-i", kitchen, "-filter_complex",
           "[0:a]pan=stereo|c0=c0|c1=c0[v];"
           "[v][1:a][2:a]amix=inputs=3:duration=first:normalize=0,"
           "loudnorm=I=-16:TP=-1.7:LRA=10,aresample=48000[out]",
           "-map", "[out]", "-c:a", "pcm_s16le", "-t", str(DURATION), path)


def assemble(audio):
    for frame in range(1, FRAME_COUNT + 1):
        path = FRAMES / f"f_{frame:04d}.png"
        if not path.is_file() or not path.stat().st_size:
            raise FileNotFoundError(f"Missing rendered frame {path}")
    # Read numbered 24 fps images. A glob would silently close gaps in an incomplete render.
    vf = ("vignette=angle=0.38,noise=alls=2:allf=t,"
          f"ass={ASS.name},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")
    tmp = OUT.with_name(OUT.stem + ".partial.mp4")
    ffmpeg("-framerate", str(FPS), "-start_number", "1", "-i", FRAMES / "f_%04d.png",
           "-i", audio, "-vf", vf, "-c:v", "libx264", "-threads", "6",
           "-preset", "medium", "-crf", "17", "-colorspace", "bt709", "-color_primaries",
           "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "160k",
           "-t", str(DURATION), "-movflags", "+faststart", tmp)
    tmp.replace(OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--captions-only", action="store_true")
    group.add_argument("--audio-only", action="store_true")
    args = parser.parse_args()
    write_captions()
    if not args.captions_only:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        audio = OUT.with_suffix(".wav")
        mix_audio(audio)
        if not args.audio_only:
            assemble(audio)
