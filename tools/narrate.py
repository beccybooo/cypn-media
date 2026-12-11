"""Make Blair narration for every scripts/*.txt that has no audio yet.

Reads CARTESIA_API_KEY from the environment (a GitHub secret).
Writes narration/audio/<name>.wav. Skips files that already exist.
"""
import json, os, pathlib, sys, urllib.request, urllib.parse

API = "https://api.cartesia.ai"
VERSION = "2026-08-14"
KEY = os.environ["CARTESIA_API_KEY"]
VOICE_NAME = os.environ.get("VOICE_NAME", "Blair")
MODEL = os.environ.get("MODEL_ID", "sonic-3.6")
LANG = os.environ.get("LANGUAGE", "en-AU")

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Cartesia-Version": VERSION,
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()

def find_voice():
    vid = os.environ.get("VOICE_ID")
    if vid:
        return vid
    q = urllib.parse.urlencode({"q": VOICE_NAME, "limit": 100})
    voices = json.loads(call("GET", f"/voices?{q}"))["data"]
    named = [v for v in voices if v["name"].split(" ")[0].lower() == VOICE_NAME.lower()]
    if not named:
        sys.exit(f"No voice called {VOICE_NAME}. Found: {[v['name'] for v in voices]}")
    v = named[0]
    print(f"Using voice: {v['name']} ({v['id']})")
    return v["id"]

def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    todo = [s for s in sorted((root / "scripts").glob("*.txt"))
            if not (root / "narration/audio" / (s.stem + ".wav")).exists()]
    if not todo:
        print("Nothing new to narrate.")
        return
    voice = find_voice()
    for s in todo:
        text = s.read_text(encoding="utf-8").strip()
        audio = call("POST", "/tts/bytes", {
            "model_id": MODEL, "transcript": text, "voice": {"id": voice},
            "language": LANG,
            "output_format": {"container": "wav", "encoding": "pcm_s16le", "sample_rate": 44100}})
        out = root / "narration/audio" / (s.stem + ".wav")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(audio)
        print(f"Narrated {s.name} -> {out.name} ({len(audio)//1024} KB)")

if __name__ == "__main__":
    main()
