# Keluarga Nara — Voice Casting (Gemini TTS, gemini-3.8-flash-tts)

Distinct voice per character, Indonesian delivery, reuse across all 47 episodes.
Batching rule (ernst): never per-line requests. Max 2 speakers per request
using `multiSpeakerVoiceConfig`. Episode 1 uses two original batches
and a third batch for the added Nara and Ibu dialogue.

| Character | Voice | Direction |
|---|---|---|
| Narrator (adult Nara remembering) | Aoede (Breezy) | cheerful bright, happily remembering (changed from Sulafat 2026-12-22, sounded depressing) |
| Nara (7) | Leda (Youthful) | bright, curious, childlike, cheerful |
| Ibu Sari | Vindemiatrix (Gentle) | warm mother, calm, loving |
| Ayah Bimo | Achird (Friendly) | warm casual father, a bit tired but sincere |
| Nenek Lastri (Ep.29+) | TBD | pick before Ep.29, distinct from Ibu |
| Bu Ratna | TBD | pick before her first line |
| Dimas | TBD | youthful male, distinct from Nara |
