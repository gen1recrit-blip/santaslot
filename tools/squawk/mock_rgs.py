#!/usr/bin/env python3
"""Local stand-in for the Stake Engine RGS, for testing the Squawk Rock front end only.
Serves the front folder and answers the wallet calls from the real math books.
Never shipped: lives outside the front bundle.

  python3 mock_rgs.py <front dir> <math dir> [port]

  POST /wallet/authenticate, /wallet/balance, /wallet/play, /wallet/end-round, /bet/event
  GET  /_force?mode=base&want=zippo      next play in that mode returns a book that has that event
  GET  /_force?mode=base&id=123          ... or that book id
  GET  /_log                             what was played
"""
import io, json, os, sys, threading, random, mimetypes, re, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import zstandard

FRONT, MATH = sys.argv[1], sys.argv[2]
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 8377
COST = {m["name"]: m["cost"] for m in json.load(open(os.path.join(MATH, "index.json")))["modes"]}
LIMIT = {"base": 6000, "chance": 3000, "fillup": 400, "premium": 400, "nitro": 1500, "midnight": 400}
BOOKS, TAGS = {}, {}
lock = threading.Lock()


def tags_of(bk):
    t = set()
    for e in bk["events"]:
        k = e.get("type", "?")
        t.add(k)
        if "kind" in e:
            t.add(str(e["kind"]))
            if "grade" in e: t.add(f'{e["kind"]}/{e["grade"]}')
        if k == "collect": t.add("collect/" + str(e.get("kind")))
    pm = bk.get("payoutMultiplier", 0)
    if pm == 0: t.add("zero")
    if pm >= 2000: t.add("big")
    if pm >= 10000: t.add("huge")
    return t


def load(mode):
    with lock:
        if mode in BOOKS: return
        out, tg = [], []
        with open(os.path.join(MATH, f"books_{mode}.jsonl.zst"), "rb") as f:
            r = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding="utf8")
            for i, line in enumerate(r):
                if i >= LIMIT.get(mode, 400): break
                bk = json.loads(line)
                out.append(line); tg.append(tags_of(bk))
        BOOKS[mode], TAGS[mode] = out, tg


SESS = {}   # sessionID -> {balance, currency, round}
FORCE = {}  # mode -> list of (want | id)
LOG = []
rng = random.Random(7)


def sess(sid, cur=None):
    s = SESS.setdefault(sid, {"balance": 1_000_000_000_000, "currency": cur or "USD", "round": None})
    if cur: s["currency"] = cur
    return s


def pick(mode):
    load(mode)
    q = FORCE.get(mode) or []
    if q:
        w = q.pop(0)
        if isinstance(w, int):
            for line in BOOKS[mode]:
                if json.loads(line)["id"] == w: return json.loads(line)
        else:
            wants = w.split(",")
            idx = [i for i, t in enumerate(TAGS[mode]) if all(x in t for x in wants)]
            if idx: return json.loads(BOOKS[mode][rng.choice(idx[:40])])
    return json.loads(rng.choice(BOOKS[mode]))


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers(); self.wfile.write(b)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS"); self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        try: body = json.loads(self.rfile.read(n) or b"{}")
        except Exception: body = {}
        p = urllib.parse.urlparse(self.path).path
        sid = body.get("sessionID") or "x"
        cur = sid.split("-")[1] if "-" in sid else None      # sessionID "t-XGC-..." picks the wallet currency
        s = sess(sid, cur)
        social = s["currency"] in ("XGC", "XSC")
        wallet = {"amount": s["balance"], "currency": s["currency"]}
        if p == "/wallet/authenticate":
            cfg = {"minBet": 100000, "maxBet": 1000000000, "stepBet": 100000, "defaultBetLevel": 1000000,
                   "betLevels": [100000, 200000, 400000, 600000, 800000, 1000000, 2000000, 5000000, 10000000, 20000000, 50000000, 100000000, 250000000, 500000000, 1000000000],
                   "jurisdiction": {"socialCasino": social, "disabledFullscreen": False, "disabledTurbo": False}}
            return self.send_json({"balance": wallet, "config": cfg, "round": s["round"]})
        if p == "/wallet/balance":
            return self.send_json({"balance": wallet})
        if p == "/wallet/play":
            mode = body.get("mode") or "base"; amt = int(body.get("amount") or 0)
            if mode not in COST: return self.send_json({"code": "ERR_VAL", "message": "unknown mode"}, 400)
            cost = round(amt * COST[mode])
            if cost > s["balance"]: return self.send_json({"code": "ERR_IPB", "message": "insufficient balance"}, 400)
            bk = pick(mode)
            pm = bk["payoutMultiplier"] / 100
            payout = round(pm * amt)
            s["balance"] -= cost
            active = payout > 0
            rd = {"betID": len(LOG) + 1, "amount": amt, "payout": payout, "payoutMultiplier": pm, "active": active, "mode": mode, "state": bk["events"]}
            s["round"] = rd if active else None
            s["pending"] = payout if active else 0
            LOG.append({"mode": mode, "id": bk["id"], "pm": pm, "cur": s["currency"]})
            return self.send_json({"balance": {"amount": s["balance"], "currency": s["currency"]}, "round": rd})
        if p == "/wallet/end-round":
            if not s.get("round"): return self.send_json({"code": "ERR_VAL", "message": "no active round"}, 400)
            s["balance"] += s.get("pending", 0); s["round"] = None
            return self.send_json({"balance": {"amount": s["balance"], "currency": s["currency"]}})
        if p == "/bet/event":
            return self.send_json({"event": body.get("event")})
        return self.send_json({"code": "ERR_VAL", "message": "no such call"}, 404)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path == "/_force":
            mode = q.get("mode", ["base"])[0]
            FORCE[mode] = []          # one wish at a time: an unplayed wish never shifts the next one
            FORCE.setdefault(mode, []).append(int(q["id"][0]) if "id" in q else q.get("want", [""])[0])
            return self.send_json({"ok": True, "queue": FORCE})
        if u.path == "/_log": return self.send_json(LOG[-50:])
        if u.path == "/_tags":
            mode = q.get("mode", ["base"])[0]; load(mode)
            c = {}
            for t in TAGS[mode]:
                for x in t: c[x] = c.get(x, 0) + 1
            return self.send_json(c)
        rel = urllib.parse.unquote(u.path).lstrip("/") or "index.html"
        path = os.path.normpath(os.path.join(FRONT, rel))
        if rel == "_fxtest.html": path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fxtest.html")
        if not (path.startswith(os.path.abspath(FRONT)) or rel == "_fxtest.html") or not os.path.isfile(path):
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        size = os.path.getsize(path)
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        if path.endswith(".webp"): ctype = "image/webp"
        if path.endswith(".js"): ctype = "text/javascript"
        rng_h = self.headers.get("Range"); start, end = 0, size - 1; code = 200
        m = re.match(r"bytes=(\d*)-(\d*)", rng_h or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1): start = int(m.group(1)); end = int(m.group(2)) if m.group(2) else size - 1
            else: start = max(0, size - int(m.group(2)))
            end = min(end, size - 1); code = 206
        self.send_response(code)
        self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1)); self.send_header("Cache-Control", "no-store")
        if code == 206: self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            try: self.wfile.write(f.read(end - start + 1))
            except (BrokenPipeError, ConnectionResetError): pass


if __name__ == "__main__":
    FRONT = os.path.abspath(FRONT)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
