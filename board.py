#!/usr/bin/env python3
"""Port board: a small board for porting, testing and fixing things. Needs Python 3.9 and nothing else.

  python3 board.py                      open http://localhost:8000 and work; changes go into data/board.json
  python3 board.py new "My project"     start your own board (the old file is kept beside it)
  python3 board.py list [COLUMN]        the cards, in order
  python3 board.py add "Title" [col=backlog] [kind=fix] [gain=2] [effort=1] [sure=1] [note="..."]
  python3 board.py set ID col=done note="..."      change a card (columns: leads backlog doing waiting done)
  python3 board.py check                what is stuck, unrated or out of order
  python3 board.py prs                  fetch the state of the tracked GitHub pull requests

A script or an AI agent can use the same commands, or write data/board.json itself: AGENTS.md describes it."""
import datetime, http.server, json, os, re, shutil, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data", "board.json")
COLS = ("leads", "backlog", "doing", "waiting", "done"); NUMBERS = ("pri", "gain", "effort", "sure", "order")
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
today = lambda: datetime.date.today().isoformat()


def load():
    with open(DATA, encoding="utf-8") as f: return json.load(f)


def save(board):
    board["saved"] = now(); tmp = DATA + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(board, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(tmp, DATA)


def fields(args):
    out = {}
    for a in args:
        k, eq, v = a.partition("=")
        if not eq: sys.exit(f"{a!r}: want name=value")
        if k in NUMBERS:
            if not re.fullmatch(r"\d+", v): sys.exit(f"{k}: want a whole number")
            v = int(v)
        if k == "col" and v not in COLS: sys.exit(f"col: want one of {', '.join(COLS)}")
        out[k] = v.split() if k == "links" else v
    return out


def score(c): return c["gain"] * (c.get("sure") or 1) / c["effort"] if c.get("gain") and c.get("effort") else None
def rows(board, col): return sorted(((i, c) for i, c in board["cards"].items() if c.get("col") == col), key=lambda x: (x[1].get("pri") or 2, x[1].get("order") or 0))


def check(board):
    out = []; back = rows(board, "backlog")
    for i, c in board["cards"].items():
        if c.get("col") == "waiting" and not c.get("waits"): out.append(f"{i}: waits, but doesn't say for what")
        if c.get("col") == "waiting" and c.get("look") and c["look"] < today(): out.append(f"{i}: should have been looked at on {c['look']}")
    for i, c in back:
        if score(c) is None and not c.get("why_order"): out.append(f"{i}: no gain and effort")
    rated = [(i, c) for i, c in back if score(c) is not None]
    for (i, a), (j, b) in zip(rated, rated[1:]):
        if score(a) + .01 < score(b) and not a.get("why_order"): out.append(f"{i} ({score(a):.1f}) stands above {j} ({score(b):.1f}): change the order or the rating, or say why in why_order")
    doing = rows(board, "doing")
    if len(doing) > 2: out.append(f"{len(doing)} cards are in progress: which of them really run?")
    return out


def pulls(board):
    items = board.setdefault("prstatus", {}).setdefault("items", {}); failed = []
    for i, p in board.get("prs", {}).items():
        proj, _, num = i.rpartition("-"); url = board["config"].get("projects", {}).get(proj, ["", ""])[1]
        m = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/pull/", url)
        if not m or not num.isdigit(): continue
        try:
            q = urllib.request.Request(f"https://api.github.com/repos/{m[1]}/pulls/{num}", headers={"User-Agent": "port-board"})
            d = json.load(urllib.request.urlopen(q, timeout=20))
        except Exception as e: failed.append(f"{i} ({e})"); continue
        state = "merged" if d.get("merged_at") else "draft" if d.get("draft") and d["state"] == "open" else d["state"]; old = items.get(i, {})
        if old.get("state") and old["state"] != state: print(f"{i}: {old['state']} -> {state}")
        items[i] = {"title": d["title"], "author": d["user"]["login"], "state": state, "changed": d["updated_at"][:10]}
    board["prstatus"].update(checked=now(), failed=failed)
    print(f"{len(items)} known, {len(failed)} could not be read (without a login GitHub allows 60 questions an hour)")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=HERE, **k)

    def mine(self): return self.headers.get("Host", "").rsplit(":", 1)[0] in ("localhost", "127.0.0.1")

    def do_GET(self):  # Only this PC's own name: another site cannot read the board through a name of its own.
        return super().do_GET() if self.mine() else self.send_error(403)

    def do_PUT(self):  # The extra header is one that other websites are not allowed to send here.
        size = self.headers.get("Content-Length", "")
        if not self.mine() or self.headers.get("X-Port-Board") != "1" or self.path.partition("?")[0] != "/data/board.json": return self.send_error(403)
        if not size.isdigit() or int(size) > 32 << 20: return self.send_error(413)
        try:
            board = json.loads(self.rfile.read(int(size)))
            if not isinstance(board, dict) or not isinstance(board.get("cards"), dict): raise ValueError
        except ValueError: return self.send_error(400)
        save(board); self.send_response(204); self.end_headers()

    def log_message(self, *a): pass


def main(a):
    if not a:
        port = int(os.environ.get("PORT", 8000)); print(f"http://localhost:{port} (Ctrl+C stops it)")
        if not load().get("config", {}).get("edit"): print('This board only shows. Start your own: python3 board.py new "My project"')
        try: http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
        except KeyboardInterrupt: return
    if a[0] == "new" and len(a) == 2:
        if os.path.exists(DATA): old = DATA.replace(".json", f".before-{datetime.datetime.now():%Y%m%d-%H%M%S}.json"); shutil.copy2(DATA, old); print("kept:", old)
        with open(os.path.join(HERE, "example", "board.json"), encoding="utf-8") as f: board = json.load(f)
        board["config"]["title"] = a[1]; os.makedirs(os.path.dirname(DATA), exist_ok=True); save(board); print("Ready. Now: python3 board.py"); return
    if a[0] == "list":
        b = load()
        for col in ([a[1]] if len(a) > 1 else COLS):
            for i, c in rows(b, col): print(f"{col:8} {i:18} {c['title']}")
        return
    if a[0] == "add" and len(a) > 1:
        b = load(); base = re.sub(r"[^a-z0-9]+", "-", a[1].lower()).strip("-")[:30] or "card"; i, n = base, 2
        while i in b["cards"]: i, n = f"{base}-{n}", n + 1
        b["cards"][i] = {"col": "leads", "kind": "issue", "pri": 2, "order": len(b["cards"]), "title": a[1], "updated": today(), **fields(a[2:])}; save(b); print(i); return
    if a[0] == "set" and len(a) > 2:
        b = load()
        if a[1] not in b["cards"]: sys.exit(f"no card {a[1]!r}: python3 board.py list")
        b["cards"][a[1]].update(fields(a[2:]), updated=today()); save(b); return
    if a[0] == "check":
        out = check(load()); print("\n".join(out) or "Nothing is stuck."); sys.exit(bool(out))
    if a[0] == "prs": b = load(); pulls(b); save(b); return
    sys.exit(__doc__)


if __name__ == "__main__": main(sys.argv[1:])
