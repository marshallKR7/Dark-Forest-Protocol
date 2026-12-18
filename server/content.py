"""Loads the campaign from content/ and computes gating.

Gating counts only *authored* problems. Chapters whose content I have not
written yet must never hard-block progress, so a chapter counts as cleared once
every authored problem in it is solved.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"


class Campaign:
    def __init__(self):
        self.reload()

    def reload(self):
        self.arc = json.loads((CONTENT / "arc.json").read_text(encoding="utf-8"))
        track_file = CONTENT / "soundtrack.json"
        self.soundtrack = json.loads(track_file.read_text(encoding="utf-8")) if track_file.exists() else {}
        self.chapters = []
        self.problems = {}
        for path in sorted(CONTENT.glob("ch*.json")):
            ch = json.loads(path.read_text(encoding="utf-8"))
            ch["_path"] = str(path)
            for p in ch["problems"]:
                p["chapter"] = ch["chapter"]
                p["chapter_topic"] = ch["topic"]
                p["chapter_codename"] = ch["codename"]
                self.problems[p["id"]] = p
            self.chapters.append(ch)
        self.chapters.sort(key=lambda c: c["chapter"])
        return self

    # -------------------------------------------------------------- soundtrack
    def track(self, pid):
        """The track earned for clearing this problem.

        Per-problem pick if there is one, otherwise the chapter's fallback, so
        chapters I have not individually scored still reward something.
        """
        st = getattr(self, "soundtrack", {}) or {}
        own = (st.get("problems") or {}).get(pid)
        if own:
            return {**own, "scope": "mission"}
        prob = self.problems.get(pid)
        if not prob:
            return None
        fallback = (st.get("chapters") or {}).get(str(prob["chapter"]))
        return {**fallback, "scope": "chapter"} if fallback else None

    # ------------------------------------------------------------------ lookup
    def problem(self, pid):
        return self.problems.get(pid)

    def chapter(self, n):
        return next((c for c in self.chapters if c["chapter"] == n), None)

    def authored(self, ch):
        return [p for p in ch["problems"] if p.get("authored")]

    # ----------------------------------------------------------------- gating
    def state(self, solved):
        """Per-chapter progress plus unlock flags, given the set of solved ids."""
        out = []
        prev_clear = True
        prev_unlocked = True
        for ch in self.chapters:
            auth = self.authored(ch)
            done = [p for p in auth if p["id"] in solved]
            # A chapter I have not authored yet must not block the ones after it:
            # otherwise reaching the content frontier hard-stops the campaign.
            clear = len(done) == len(auth) if auth else True
            # Unlock requires an unbroken chain: a locked predecessor keeps this
            # chapter locked even when the predecessor has no content to clear.
            unlocked = prev_unlocked and prev_clear
            out.append({
                "chapter": ch["chapter"],
                "topic": ch["topic"],
                "codename": ch["codename"],
                "hook": ch["hook"],
                "viz": ch.get("viz"),
                "total": len(ch["problems"]),
                "authored": len(auth),
                "solved": len(done),
                "cleared": clear and bool(auth),
                "unlocked": unlocked,
                "awaiting": not auth,
                "pending_content": len(ch["problems"]) - len(auth),
                "problems": [{
                    "id": p["id"],
                    "title": p["title"],
                    "difficulty": p["difficulty"],
                    "order": p["order"],
                    "authored": bool(p.get("authored")),
                    "solved": p["id"] in solved,
                    "locked": not unlocked,
                    "leetcode": p.get("leetcode"),
                    "neetcode": p.get("neetcode"),
                    "story_title": (p.get("story") or {}).get("title"),
                } for p in ch["problems"]],
            })
            prev_clear = clear
            prev_unlocked = unlocked
        return out

    def is_unlocked(self, pid, solved):
        p = self.problem(pid)
        if not p:
            return False
        for ch in self.state(solved):
            if ch["chapter"] == p["chapter"]:
                return ch["unlocked"]
        return False

    # ---------------------------------------------------------------- directive
    def directive(self, solved, due_echoes):
        """Today's orders: the next unsolved authored problem, plus echo reviews."""
        nxt = None
        for ch in self.chapters:
            unlocked = self.state(solved)
            chs = next(c for c in unlocked if c["chapter"] == ch["chapter"])
            if not chs["unlocked"]:
                break
            for p in sorted(self.authored(ch), key=lambda x: x["order"]):
                if p["id"] not in solved:
                    nxt = p
                    break
            if nxt:
                break

        echoes = []
        for e in due_echoes[:2]:
            p = self.problem(e["problem_id"])
            if p:
                echoes.append({"id": p["id"], "title": p["title"],
                               "difficulty": p["difficulty"],
                               "chapter": p["chapter"], "stage": e["stage"]})
        return {
            "next": ({"id": nxt["id"], "title": nxt["title"],
                      "difficulty": nxt["difficulty"], "chapter": nxt["chapter"],
                      "codename": nxt["chapter_codename"],
                      "story_title": (nxt.get("story") or {}).get("title")}
                     if nxt else None),
            "echoes": echoes,
        }

    # ------------------------------------------------------------------ payload
    def payload(self, pid, lang, solved):
        """Everything the mission view needs for one problem."""
        p = self.problem(pid)
        if not p:
            return None
        spec = p.get("spec") or {}
        starters = p.get("starters") or {}
        return {
            "id": p["id"],
            "title": p["title"],
            "difficulty": p["difficulty"],
            "chapter": p["chapter"],
            "chapter_topic": p["chapter_topic"],
            "chapter_codename": p["chapter_codename"],
            "order": p["order"],
            "authored": bool(p.get("authored")),
            "solved": pid in solved,
            "leetcode": p.get("leetcode"),
            "neetcode": p.get("neetcode"),
            "story": p.get("story") or {},
            "spec": spec,
            "starter": starters.get(lang, ""),
            "starters": starters,
            "hints": p.get("hints") or [],
            "complexity": p.get("complexity") or {},
            "viz": p.get("viz"),
            "viz_input": p.get("viz_input"),
            "boss": p["difficulty"] == "Hard",
            "visible_tests": [t for t in (p.get("tests") or []) if t.get("visible")],
            "n_tests": len(p.get("tests") or []),
            "track": self.track(pid) if pid in solved else None,
            "has_track": self.track(pid) is not None,
        }

    def judge_spec(self, pid):
        p = self.problem(pid)
        if not p or not p.get("authored"):
            return None, None
        return p.get("judge") or {}, p.get("tests") or []
