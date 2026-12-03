"""Ask a model that can hear to describe an audio file. python3 listen.py <audio file> "<question>" [model]"""
import base64, json, os, subprocess, sys, tempfile, urllib.request, urllib.error
KEY = open(os.path.expanduser("~/.secrets/openrouter")).read().strip()
path, q = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else "google/gemini-4-carbon"
tmp = tempfile.mktemp(suffix=".mp3")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", path, "-c:a", "libmp3lame", "-b:a", "128k", tmp], check=True)
b64 = base64.b64encode(open(tmp, "rb").read()).decode(); os.remove(tmp)
body = {"model": model, "messages": [{"role": "user", "content": [
    {"type": "input_audio", "input_audio": {"data": b64, "format": "mp3"}}, {"type": "text", "text": q}]}]}
req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                             headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=300) as r: d = json.load(r)
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read()[:600].decode("utf8", "replace")); sys.exit(1)
if d.get("error"): print("ERR", json.dumps(d["error"])[:500]); sys.exit(1)
print(d["choices"][0]["message"].get("content"))
print("[cost", d.get("usage", {}).get("cost"), "]")
