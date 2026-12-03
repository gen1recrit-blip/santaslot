"""OpenRouter -> Google Lyria 3 (music). python3 lyria.py <out stem> <clip|pro> "<prompt>" [seed]
Writes <stem>.<ext> (whatever format comes back) and <stem>.txt (any text the model sent)."""
import base64, json, os, sys, urllib.request, urllib.error
KEY = open(os.path.expanduser("~/.secrets/openrouter")).read().strip()
stem, kind, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
body = {"model": f"google/lyria-3-{kind}-preview", "modalities": ["audio", "text"], "stream": True,
        "messages": [{"role": "user", "content": prompt}]}
if len(sys.argv) > 4: body["seed"] = int(sys.argv[4])
req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                             headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
audio, text, meta, keys = [], [], {}, set()
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        for line in r:
            line = line.decode("utf8", "replace").strip()
            if not line.startswith("data:"): continue
            p = line[5:].strip()
            if p == "[DONE]": break
            try: d = json.loads(p)
            except Exception: continue
            if d.get("error"): print("ERR", json.dumps(d["error"])[:600]); sys.exit(1)
            if d.get("usage"): meta["usage"] = d["usage"]
            for c in d.get("choices", []):
                dl = c.get("delta", {}); keys |= set(dl.keys())
                if dl.get("content"): text.append(dl["content"])
                a = dl.get("audio")
                if a:
                    keys |= {"audio." + k for k in a}
                    if a.get("data"): audio.append(a["data"])
                    if a.get("transcript"): text.append(a["transcript"])
                    for k in a:
                        if k not in ("data", "transcript"): meta["audio_" + k] = a[k]
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read()[:800].decode("utf8", "replace")); sys.exit(1)
raw = base64.b64decode("".join(audio)) if audio else b""
ext = "bin"
if raw[:4] == b"RIFF": ext = "wav"
elif raw[:3] == b"ID3" or raw[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"): ext = "mp3"
elif raw[:4] == b"OggS": ext = "ogg"
elif raw[:4] == b"fLaC": ext = "flac"
elif raw[4:8] == b"ftyp": ext = "m4a"
open(f"{stem}.{ext}", "wb").write(raw)
open(f"{stem}.txt", "w").write("".join(text))
print(stem, ext, len(raw), "bytes | keys", sorted(keys), "| meta", json.dumps(meta)[:400])
