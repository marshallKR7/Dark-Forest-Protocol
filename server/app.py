#!/usr/bin/env python3.13
"""DARK FOREST PROTOCOL — local game server. Python stdlib only."""
from __future__ import annotations

import json
import mimetypes
import os
import sys
import time
import webbrowser
from datetime import datetime
import socketserver
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from content import Campaign          # noqa: E402
from judge import judge               # noqa: E402
from progress import Progress         # noqa: E402

PORT = int(os.environ.get("DF150_PORT", "7331"))
WEB = ROOT / "web"

campaign = Campaign()
progress = Progress()


def norm_complexity(s):
    """Loose match on declared complexity: O(n log n) == o(nlogn)."""
    return "".join((s or "").lower().split()).replace("*", "").replace("^", "")


class Handler(BaseHTTPRequestHandler):
    server_version = "DarkForest/1.0"

    def log_message(self, fmt, *args):
        if os.environ.get("DF150_VERBOSE"):
            sys.stderr.write(f"  {fmt % args}\n")

    # ------------------------------------------------------------------- utils
    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    # Pin the content types we serve. On Windows, mimetypes.guess_type reads the
    # registry, where .css/.js are routinely mis-mapped — and a wrong .css type
    # makes the browser drop the stylesheet, so the game would load unstyled.
    STATIC_TYPES = {
        ".html": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".svg": "image/svg+xml",
        ".ico": "image/x-icon",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
    }

    def _static(self, rel):
        path = (WEB / rel).resolve()
        if not str(path).startswith(str(WEB.resolve())) or not path.is_file():
            self.send_error(404)
            return
        ctype = self.STATIC_TYPES.get(path.suffix.lower())
        if not ctype:
            ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    # --------------------------------------------------------------------- GET
    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        p = u.path

        if p == "/":
            return self._static("index.html")
        if p == "/problem":
            return self._static("problem.html")
        if p == "/stats":
            return self._static("stats.html")
        if p == "/soundtrack":
            return self._static("soundtrack.html")
        if not p.startswith("/api/"):
            return self._static(p.lstrip("/"))

        solved = progress.solved_ids()

        if p == "/api/state":
            xp = progress.total_xp()
            return self._json({
                "arc": {k: campaign.arc[k] for k in ("title", "subtitle", "premise")},
                "xp": xp,
                "rank": Progress.rank_for(xp, campaign.arc),
                "streak": progress.streak(),
                "streak_best": progress.get("streak_best", 0),
                "chapters": campaign.state(solved),
                "totals": {"solved": len(solved), "problems": len(campaign.problems),
                           "authored": sum(1 for x in campaign.problems.values()
                                           if x.get("authored"))},
                "stats": progress.stats(),
            })

        if p == "/api/directive":
            return self._json(campaign.directive(solved, progress.due_echoes()))

        if p == "/api/problem":
            pid = (q.get("id") or [""])[0]
            lang = (q.get("lang") or ["java"])[0]
            data = campaign.payload(pid, lang, solved)
            if not data:
                return self._json({"error": "unknown problem"}, 404)
            if not campaign.is_unlocked(pid, solved):
                return self._json({"error": "locked", "chapter": data["chapter"]}, 403)
            sess = progress.session(pid)
            data["session"] = {"hints_used": sess["hints_used"],
                               "viz_peeked": bool(sess["viz_peeked"]),
                               "started_at": sess["started_at"]}
            data["draft"] = progress.load_draft(pid, lang)
            data["is_echo"] = any(e["problem_id"] == pid for e in progress.due_echoes())
            return self._json(data)

        if p == "/api/stats":
            return self._json({"stats": progress.stats(),
                               "calendar": progress.calendar(),
                               "chapters": campaign.state(solved),
                               "solves": progress.solve_rows()})

        if p == "/api/soundtrack":
            out = []
            for ch in campaign.chapters:
                rows = []
                for x in ch["problems"]:
                    t = campaign.track(x["id"])
                    if not t:
                        continue
                    earned = x["id"] in solved
                    rows.append({
                        "problem_id": x["id"], "problem": x["title"],
                        "difficulty": x["difficulty"], "earned": earned,
                        "scope": t.get("scope"),
                        # Withhold the pick itself until the mission is cleared.
                        "artist": t["artist"] if earned else None,
                        "title": t["title"] if earned else None,
                        "album": t.get("album") if earned else None,
                        "why": t.get("why") if earned else None,
                    })
                if rows:
                    out.append({"chapter": ch["chapter"], "codename": ch["codename"],
                                "topic": ch["topic"], "tracks": rows})
            return self._json({"chapters": out,
                               "earned": sum(1 for c in out for r in c["tracks"] if r["earned"]),
                               "total": sum(len(c["tracks"]) for c in out)})

        if p == "/api/lore":
            seen = progress.lore_seen()
            out = []
            for ch in campaign.chapters:
                frags = [{"id": x["id"], "title": x["title"],
                          "fragment": (x.get("story") or {}).get("reward"),
                          "seen": x["id"] in seen}
                         for x in ch["problems"]
                         if (x.get("story") or {}).get("reward")]
                if frags:
                    out.append({"chapter": ch["chapter"], "codename": ch["codename"],
                                "topic": ch["topic"], "fragments": frags})
            return self._json({"chapters": out})

        return self._json({"error": "no such endpoint"}, 404)

    # -------------------------------------------------------------------- POST
    def do_POST(self):
        p = urlparse(self.path).path
        try:
            body = self._body()
        except json.JSONDecodeError:
            return self._json({"error": "bad json"}, 400)

        if p == "/api/run":
            return self._run(body)
        if p == "/api/hint":
            pid, tier = body.get("id"), int(body.get("tier", 1))
            used = progress.use_hint(pid, tier)
            prob = campaign.problem(pid) or {}
            hints = prob.get("hints") or []
            return self._json({"tier": used,
                               "text": hints[tier - 1] if tier - 1 < len(hints) else None,
                               "penalty": campaign.arc["xp"]["hint_penalty"][
                                   min(tier, 3) - 1]})
        if p == "/api/declare":
            pid = body.get("id")
            prob = campaign.problem(pid) or {}
            want = prob.get("complexity") or {}
            got_t, got_s = body.get("time", ""), body.get("space", "")
            correct = (norm_complexity(got_t) == norm_complexity(want.get("time"))
                       and norm_complexity(got_s) == norm_complexity(want.get("space")))
            progress.db.execute(
                "UPDATE session_state SET declared=? WHERE problem_id=?",
                (json.dumps({"time": got_t, "space": got_s, "correct": bool(correct)}), pid))
            progress.session(pid)
            progress.db.commit()
            return self._json({"recorded": True})
        if p == "/api/draft":
            progress.save_draft(body.get("id"), body.get("lang", "java"), body.get("code", ""))
            return self._json({"saved": True})
        if p == "/api/event":
            kind = body.get("kind")
            if kind == "viz_peek":
                progress.peek_viz(body.get("id"))
            elif kind == "lore_seen":
                progress.mark_lore(body.get("id"))
            return self._json({"ok": True})
        if p == "/api/reload":
            campaign.reload()
            return self._json({"chapters": len(campaign.chapters),
                               "problems": len(campaign.problems)})
        return self._json({"error": "no such endpoint"}, 404)

    # ---------------------------------------------------------------- judging
    def _run(self, body):
        pid = body.get("id")
        lang = body.get("lang", "java")
        code = body.get("code", "")
        mode = body.get("mode", "run")

        prob = campaign.problem(pid)
        if not prob:
            return self._json({"error": "unknown problem"}, 404)
        solved_before = progress.solved_ids()
        if not campaign.is_unlocked(pid, solved_before):
            return self._json({"error": "locked"}, 403)

        spec, tests = campaign.judge_spec(pid)
        if not spec:
            return self._json({"error": "this mission has no test suite yet"}, 409)

        progress.save_draft(pid, lang, code)
        result = judge(spec, tests, code, lang=lang, visible_only=(mode == "run"))

        if mode != "submit":
            return self._json({"mode": "run", **result})

        progress.log_attempt(pid, lang, result["ok"], result["passed"], result["total"])
        award = None
        if result["ok"]:
            sess = progress.session(pid)
            secs = 0
            if sess.get("started_at"):
                try:
                    secs = int((datetime.now()
                                - datetime.fromisoformat(sess["started_at"])).total_seconds())
                except ValueError:
                    secs = 0
            if pid in solved_before:
                award = progress.award_echo(pid, prob["difficulty"], campaign.arc)
                award["echo"] = True
            else:
                award = progress.award(pid, prob["chapter"], prob["difficulty"],
                                       lang, campaign.arc, seconds=secs)
                award["echo"] = False
            progress.mark_lore(pid)

        solved_after = progress.solved_ids()
        xp = progress.total_xp()
        return self._json({
            "mode": "submit", **result,
            "award": award,
            "xp": xp,
            "rank": Progress.rank_for(xp, campaign.arc),
            "chapters": campaign.state(solved_after),
            "reward": (prob.get("story") or {}).get("reward") if result["ok"] else None,
            "track": campaign.track(pid) if result["ok"] else None,
            "chapter_cleared": next(
                (c["cleared"] for c in campaign.state(solved_after)
                 if c["chapter"] == prob["chapter"]), False) if result["ok"] else False,
            "cinematic": _cinematic(prob, solved_after) if result["ok"] else None,
        })


def _cinematic(prob, solved):
    ch = campaign.chapter(prob["chapter"])
    if not ch:
        return None
    auth = campaign.authored(ch)
    if auth and all(p["id"] in solved for p in auth):
        return ch.get("cinematic") or {
            "codename": ch["codename"],
            "text": f"Chapter {ch['chapter']} — {ch['codename']} — is closed. "
                    f"The next sector is live.",
        }
    return None


class Server(ThreadingHTTPServer):
    """ThreadingHTTPServer with the startup DNS lookup removed.

    http.server's server_bind() calls socket.getfqdn(host) between bind() and
    listen(). That is a reverse-DNS query, and it blocks for a long time when
    DNS is slow or absent — leaving the port bound but not listening, so the
    game appears to hang on launch. Offline play is a hard requirement here, so
    the hostname is simply hard-coded.
    """

    daemon_threads = True
    allow_reuse_address = True

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name = "localhost"
        self.server_port = self.server_address[1]


def main():
    srv = Server(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    n_auth = sum(1 for p in campaign.problems.values() if p.get("authored"))
    # Classic cmd.exe renders raw ANSI codes as garbage, so drop colour on Windows.
    amber, under, off = ("\033[38;5;208m", "\033[4m", "\033[0m") if os.name != "nt" else ("", "", "")
    print(f"\n  {amber}◆ DARK FOREST PROTOCOL{off}")
    print(f"    {len(campaign.chapters)} chapters · {len(campaign.problems)} problems · "
          f"{n_auth} authored")
    print(f"    XP {progress.total_xp()} · "
          f"{Progress.rank_for(progress.total_xp(), campaign.arc)['name']} · "
          f"streak {progress.streak()}d")
    print(f"\n    {under}{url}{off}\n    ctrl-c to stand down\n", flush=True)
    if "--no-browser" not in sys.argv:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n  standing down.\n")


if __name__ == "__main__":
    main()
