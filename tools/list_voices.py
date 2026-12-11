import json, os, urllib.request, urllib.parse
q = urllib.parse.urlencode({"q": os.environ.get("Q", "Blair"), "limit": 100})
req = urllib.request.Request(f"https://api.cartesia.ai/voices?{q}", headers={
    "Authorization": f"Bearer {os.environ['CARTESIA_API_KEY']}", "Cartesia-Version": "2026-08-14"})
for v in json.loads(urllib.request.urlopen(req).read())["data"]:
    acc = [a.get("locale") for a in (v.get("accents") or [])]
    print("VOICE |", v["id"], "|", v["name"], "|", v.get("language"), acc, "|", v.get("tagline") or "", "|", (v.get("description") or "")[:120])
