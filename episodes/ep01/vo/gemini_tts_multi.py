#!/usr/bin/env python3
"""Multi-speaker Gemini TTS (max 2 speakers) via custom.gemini credential flow.
No raw keys: hsurr surrogate swapped by Muse for approved host only."""
import argparse, base64, json, sys, urllib.error, urllib.request, wave
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import read_json_response, url_with_surrogate_query_param

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
HOSTS = ["generativelanguage.googleapis.com"]
CONNECTION = "custom.gemini"
SAMPLE_RATE = 24000

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")

def tts_multi(lines, speakers, model, timeout=180):
    """lines: [{speaker, style, text}]; speakers: [(name, voiceName)] max 2.
    Each text part carries speech_metadata.speaker (+style) per API."""
    url = url_with_surrogate_query_param(
        f"{API_BASE}/{model}:generateContent", CONNECTION, allowed_hosts=HOSTS)
    body = {
        "contents": [{"parts": [
            {"text": ln["text"],
             "speech_metadata": {"speaker": ln["speaker"], "style": ln.get("style", "")}}
            for ln in lines]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "multiSpeakerVoiceConfig": {
                    "speakerVoiceConfigs": [
                        {"speaker": name,
                         "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}
                        for name, voice in speakers
                    ]
                }
            },
        },
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=timeout) as r:
            resp = read_json_response(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Gemini TTS multi -> HTTP {e.code}: {e.read().decode(errors='replace')[:600]}") from e
    part = resp["candidates"][0]["content"]["parts"][0]
    return base64.b64decode(part["inlineData"]["data"])

def write_wav(pcm, path):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--lines-json", required=True)
    p.add_argument("--speaker", action="append", required=True,
                   help="Name=Voice, repeat max 2")
    p.add_argument("--model", default="gemini-3.8-flash-tts")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    speakers = [tuple(s.split("=", 1)) for s in a.speaker]
    assert len(speakers) <= 2
    lines = json.load(open(a.lines_json))
    pcm = tts_multi(lines, speakers, a.model)
    write_wav(pcm, a.out)
    print(f"{a.out} ({len(pcm)/2/SAMPLE_RATE:.1f}s)")
