# AGENTS.md — Keluarga Nara

Ramadan mini-series: 47 episodes x 1 minute, 9:16, Blender + Gemini TTS.

## Skills in this repo

- **keluarga-nara-production** — `skills/keluarga-nara-production/SKILL.md`
  (also linked at `.agents/skills/keluarga-nara-production/`).
  Read it before animating/rendering any episode, generating voiceover,
  or QA-ing a finished episode. It locks: warm natural palette, Eevee
  cinematic recipe, expression/blink/eye/lip-sync requirements, Gemini
  `gemini-3.8-flash-tts` VO batched max-2-speakers per API hit (never
  per line), locked voice casting, caption rules, and the QA checklist.

## Ground rules

- Scripts in `scripts/` are the source of truth for dialogue/narrator lines.
- Celengan is a TABUNG (cylinder), never ayam. Palette warm, never teal/pink.
- Approve the Ep.1 sample before batching; never publish/push a sample
  before ernst approves it.
- Never commit API keys or credentials; VO keys come from the registered
  Gemini connector flow.
