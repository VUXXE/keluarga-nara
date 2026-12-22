---
name: keluarga-nara-production
description: >-
  Produce a Keluarga Nara Ramadan mini-series episode (47 x 1 minute, 9:16,
  Facebook) in Blender with Eevee cinematic rendering and Gemini TTS
  voiceover (gemini-3.8-flash-tts, distinct voice per character, batched
  2-speaker requests). Use when animating/rendering any episode, generating
  its VO, or checking a finished episode before publish.
---

# Keluarga Nara — Episode Production Skill

One episode = 60 seconds, vertical 9:16, one Indonesian family, daily
Ramadan countdown (Ep.1 "47 hari lagi…" → Ep.47 tarawih night).
Approve Ep.1 sample before batching later episodes. Never publish or push
a sample before ernst approves it.

## Assets in this repo

- `scripts/scripts-47.md` — dialogue for all 47 episodes (source of truth).
- `scripts/narrator-format.md` — narrator (adult Nara remembering) hook +
  reflection lines for all 47 episodes.
- `scripts/series-bible.md`, `scripts/episodes-47.md` — arcs and episode map.
- `models/cast/` — six animation-ready characters (IK rig + pose/expression
  library) + GLB exports. Cast: Nara, Ibu Sari, Ayah Bimo, Nenek Lastri
  (from Ep.29), Bu Ratna, Dimas. NPCs are recolors (warung elder Ep.12,
  marbot Ep.27, market seller Ep.41). Narrator is voice-only.
- `environments/<slug>/` — 9 Blender sets, each `build_<slug>.py` +
  `<slug>.blend` + `preview-<slug>.png`: kitchen, living-room,
  prayer-corner, bedroom, porch-street (Bu Ratna/Dimas redresses are hidden
  collections), school, warung, market, mosque (interior = `MOSQUE_INTERIOR`
  collection).
- `design/environments.md` — environment bible. `rig/RIG-SPEC.md` — rig spec.

## Locked look

- Ultra-low-poly, flat color, dot eyes, mitten hands, rigid 1.0 weights,
  dress/sarong cones for Ibu/Nenek/Bu Ratna. Easy rigging beats detail.
- Warm natural palette ONLY: cream, muted sage, terracotta clay, jute,
  linen, rattan, wood, star yellow. Never teal/pink-heavy.
- Hero props: giant kitchen calendar with gold star stickers (one more per
  episode, 47 by Ep.47), celengan **tabung** (cylinder — never ayam),
  paper lantern, star prayer mat, mukena, wall clock, fridge, bedug.
- Scale 1 unit = 1 m (Ayah ~1.62 m, Nara ~1.10 m). Interiors: 3 walls,
  camera side open for 9:16.

## Episode structure (60s)

1. **0–5s** Narrator hook + big countdown text ("47 hari lagi…").
2. **5–45s** Family dialogue scene from `scripts-47.md`.
3. **45–55s** Narrator reflection, warm not preachy. Never over dialogue.
4. **55–60s** Ending text: comment question + next-episode teaser; return
   to calendar close-up for loop.

Captions burned in, large, phone-readable (many viewers watch muted):
narrator = white, dialogue = yellow + speaker name. Caption text must match
the script exactly — check spelling in rendered frames, no typos.

## Animation (Blender, Eevee cinematic)

Engine: **Eevee** (ernst's call), but it must still look cinematic:

- Color management AgX/Filmic + slight contrast look.
- Bloom/glare on lamp + dusk window; ambient occlusion + soft shadows.
- Gentle depth of field focused on characters/calendar.
- Warm practical light (lamp/lantern) vs dusk window contrast.
- Subtle vignette + film grain (compositor or ffmpeg). No letterbox, 9:16 full.
- Slow cinematic camera: calendar close-up → pull back to family wide →
  gentle push-ins on speakers → calendar close-up ending. Slight parallax.

Motion must be **visible** — a claimed animation that doesn't visibly move
is a fail. Per episode, at minimum: speaker gestures, head turns/tilts,
idle sway/breathing on everyone, blinks if expression system allows, and
the episode's hero-prop beat (point at calendar, place star sticker, shake
celengan tabung, raise pinky promise, hang lantern, etc.).

### Expressions & lip-sync (use them — no stiff faces)

Every cast character ships an `Expressions` shape-key set + actions:
emotions (Senyum, Tertawa, Sedih, Marah, Kaget, Khawatir, Bingung, Lelah,
Bangga, Cemberut), eyes (Blink.L/R, HappyEyes.L/R, LookLeft/Right/Up/Down),
visemes (AA, I, U, E, O, MBP, FV, L, TDN, SZ, KG, CH), actions
`Emosi • *`, `Mata • *`, `Bibir • *`, `Pose • *`.

Per episode, mandatory:
- Emotion changes per beat with eased transitions (no pops).
- Natural blinks every ~2–4s per character, offset from each other.
- Eye direction follows attention (calendar, current speaker, hero prop).
- Lip-sync approximation while speaking: viseme shape keys synced to VO
  line timing, syllable-ish rhythm, MBP closures, mouth rest when silent.
  A frozen mouth while VO plays is a fail.
- HappyEyes at warm beats. Verify faces visibly differ across extracted
  QA frames.

Headless note: Eevee in background Blender needs EGL. If `libEGL.so.1` is
missing, install/extract mesa EGL libs (`libegl1`, `libgl1-mesa-dri`) or run
under `xvfb-run` / EGL surfaceless. Verify one Eevee frame against the
approved keyframe look before rendering the full episode. Do not silently
fall back to Cycles.

Suggested render: 720×1280 (540×960 acceptable for sample), 24 fps
(12 fps minimum if needed), PNG sequence → ffmpeg H.264 MP4 + AAC audio.

## Voiceover (Gemini TTS, batched — never per line)

Model: **`gemini-3.8-flash-tts`** via the gemini-tts skill
(github.com/VUXXE/gemini-tts). API key comes from the registered Gemini
connector credential flow — never hardcode, print, log, or commit keys.

Hard limits that shape the workflow:

- **Max 2 speakers per request** (`multiSpeakerVoiceConfig`). One hit
  cannot carry 4 distinct voices.
- Free tier ~10 requests/day/model, ~3 RPM → pace requests ~18–20s apart.
- Therefore: **batch, never generate per line.** Pair speakers so an
  episode takes the fewest hits (usually 2). Ep.1 pattern:
  - Hit 1: Nara + Ibu (main dialogue, script order)
  - Hit 2: Narrator + Ayah (hook/reflection + promise lines)
  For other episodes, pair whoever appears; a 2-character episode = 1 hit.
- Each hit: parts in script order, `speechMetadata.speaker` matching
  `speakerVoiceConfigs`, `speechMetadata.style` per part for delivery.
  Keep `text` verbatim (no stage directions in text — the model reads them
  aloud); convert cues to style or vocal tags (`<sigh>`, `<laugh>`,
  `<breath>`, `<short pause>`).
- If quota 429 hits: stop and report. Do not silently switch models.

### Voice casting (locked, reuse all 47 episodes)

| Character | Voice | Delivery |
|---|---|---|
| Narrator (adult Nara) | Aoede (Breezy) | cheerful, bright, happily remembering (Sulafat sounded depressing — ernst 2026-12-22) |
| Nara (7) | Leda (Youthful) | bright, curious, childlike |
| Ibu Sari | Vindemiatrix (Gentle) | warm mother |
| Ayah Bimo | Achird (Friendly) | warm, casual father |
| Nenek Lastri | Gacrux (Mature) | wise grandmother |
| Bu Ratna | Achernar (Soft) | soft elderly neighbour |
| Dimas | Puck (Upbeat) | energetic kid friend |

All delivery in natural everyday Indonesian.

### Sync

1. Split each hit's WAV into lines with ffmpeg `silencedetect`.
2. Measure line durations (`ffprobe`); place lines at their scene beats
   with small pauses; loudness-normalize the assembled track.
3. Sync burned captions to actual VO timing; adjust animation beats to
   the VO, not the other way around.

## Assembly & QA checklist

- [ ] MP4 9:16, ~60s, H.264 + AAC, VO audible, captions burned in.
- [ ] Extract frames at ~2s/10s/25s/40s/50s/58s from the FINAL mp4 and
      look at them: caption spelling exact, poses differ across frames
      (real motion), hero props present, no black/broken frames.
- [ ] `ffprobe` duration/resolution/fps/audio stream confirmed.
- [ ] Countdown number correct for the episode; star stickers on calendar
      match episode count.
- [ ] Celengan is tabung; palette warm; no teal/pink creep.
- [ ] Sample shown to ernst and approved before push/publish/batch.

## Per-episode file layout

```
episodes/epXX/
  build_epXX.py        # scene + animation build (reproducible)
  epXX.blend
  vo/                  # batched hit WAVs + split lines + manifest
  epXX.mp4             # final, only after approval to keep/push
```

## Standing rules from ernst (2026-12-22)

- **No cliffhangers.** Every episode ends warm and closed — no teasing
  future conflict, no next-episode teaser card. A gentle comment question
  is allowed only if it does not tease; safer is a warm self-contained
  closing line (e.g. "47 hari lagi menuju Ramadan 🌙").
- **Tone: cheerful, hopeful, warm anticipation** — never depressing or
  melancholic. This applies especially to VO delivery: bright, smiling,
  upbeat Indonesian; narrator remembering happily. (Scene/3D look was
  approved as-is; do not darken the grade for mood.)
- **2-second lead-in silence** before the first spoken line of every
  episode, so the opening is never cut off. Opening shot/countdown text
  may show during the pause; total may run ~62s, do not compress speech.
- Say **"janji"**, never "janji kelingking" (dialogue, narration, captions).
