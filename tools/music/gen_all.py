import json, subprocess, sys, os
P = json.load(open("prompts.json")); want = sys.argv[1:] or list(P)
procs = {k: subprocess.Popen([sys.executable, "lyria.py", f"raw/{k}", "pro", P[k]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for k in want}
for k, p in procs.items():
    out = p.communicate()[0].strip().replace("\n", " | ")
    print(k, "->", out[:330], flush=True)
