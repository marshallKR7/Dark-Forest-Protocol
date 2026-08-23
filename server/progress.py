"""Persistent campaign state: XP, ranks, streaks, chapter gating, echo reviews.

sqlite3 from the stdlib, one file under data/. Everything the game knows about
you survives a restart; nothing lives only in memory.
"""
from __future__ import annotations

import json
import os
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# DF150_DB lets a test run against a scratch save instead of the real one.
DB_PATH = Path(os.environ.get("DF150_DB") or (ROOT / "data" / "progress.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS solves (
    problem_id   TEXT PRIMARY KEY,
    chapter      INTEGER NOT NULL,
    difficulty   TEXT NOT NULL,
    lang         TEXT NOT NULL,
    solved_on    TEXT NOT NULL,
    attempts     INTEGER NOT NULL DEFAULT 1,
    first_try    INTEGER NOT NULL DEFAULT 0,
    hints_used   INTEGER NOT NULL DEFAULT 0,
    viz_peeked   INTEGER NOT NULL DEFAULT 0,
    complexity_ok INTEGER NOT NULL DEFAULT 0,
    seconds      INTEGER NOT NULL DEFAULT 0,
    xp           INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS attempts (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    problem_id TEXT NOT NULL,
    lang       TEXT NOT NULL,
    at         TEXT NOT NULL,
    passed     INTEGER NOT NULL,
    n_passed   INTEGER NOT NULL DEFAULT 0,
    n_total    INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS echoes (
    problem_id TEXT PRIMARY KEY,
    stage      INTEGER NOT NULL DEFAULT 0,
    due_on     TEXT NOT NULL,
    last_on    TEXT
);
CREATE TABLE IF NOT EXISTS drafts (
    problem_id TEXT NOT NULL,
    lang       TEXT NOT NULL,
    code       TEXT NOT NULL,
    saved_at   TEXT NOT NULL,
    PRIMARY KEY (problem_id, lang)
);
CREATE TABLE IF NOT EXISTS session_state (
    problem_id  TEXT PRIMARY KEY,
    hints_used  INTEGER NOT NULL DEFAULT 0,
    viz_peeked  INTEGER NOT NULL DEFAULT 0,
    started_at  TEXT,
    declared    TEXT
);
CREATE TABLE IF NOT EXISTS kv (
    k TEXT PRIMARY KEY,
    v TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lore (
    problem_id TEXT PRIMARY KEY,
    seen_on    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_attempts_problem ON attempts(problem_id);
"""


def _today():
    return date.today().isoformat()


class Progress:
    def __init__(self, path=DB_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.db.commit()

    # ------------------------------------------------------------- kv helpers
    def get(self, key, default=None):
        row = self.db.execute("SELECT v FROM kv WHERE k=?", (key,)).fetchone()
        return json.loads(row["v"]) if row else default

    def set(self, key, value):
        self.db.execute("INSERT INTO kv(k,v) VALUES(?,?) "
                        "ON CONFLICT(k) DO UPDATE SET v=excluded.v",
                        (key, json.dumps(value)))
        self.db.commit()

    # ---------------------------------------------------------------- solving
    def is_solved(self, pid):
        return self.db.execute("SELECT 1 FROM solves WHERE problem_id=?", (pid,)).fetchone() is not None

    def solved_ids(self):
        return {r["problem_id"] for r in self.db.execute("SELECT problem_id FROM solves")}

    def solve_rows(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM solves ORDER BY solved_on")]

    def attempt_count(self, pid):
        row = self.db.execute("SELECT COUNT(*) n FROM attempts WHERE problem_id=? AND passed=0",
                              (pid,)).fetchone()
        return row["n"]

    def log_attempt(self, pid, lang, passed, n_passed, n_total):
        self.db.execute(
            "INSERT INTO attempts(problem_id,lang,at,passed,n_passed,n_total) VALUES(?,?,?,?,?,?)",
            (pid, lang, datetime.now().isoformat(timespec="seconds"),
             int(bool(passed)), n_passed, n_total))
        self.db.commit()

    # --------------------------------------------------------- session tracking
    def session(self, pid):
        row = self.db.execute("SELECT * FROM session_state WHERE problem_id=?", (pid,)).fetchone()
        if row:
            return dict(row)
        self.db.execute("INSERT INTO session_state(problem_id,started_at) VALUES(?,?)",
                        (pid, datetime.now().isoformat(timespec="seconds")))
        self.db.commit()
        return {"problem_id": pid, "hints_used": 0, "viz_peeked": 0,
                "started_at": datetime.now().isoformat(timespec="seconds"), "declared": None}

    def use_hint(self, pid, tier):
        s = self.session(pid)
        new = max(s["hints_used"] or 0, int(tier))
        self.db.execute("UPDATE session_state SET hints_used=? WHERE problem_id=?", (new, pid))
        self.db.commit()
        return new

    def peek_viz(self, pid):
        self.session(pid)
        self.db.execute("UPDATE session_state SET viz_peeked=1 WHERE problem_id=?", (pid,))
        self.db.commit()

    def declare(self, pid, time_c, space_c):
        self.session(pid)
        self.db.execute("UPDATE session_state SET declared=? WHERE problem_id=?",
                        (json.dumps({"time": time_c, "space": space_c}), pid))
        self.db.commit()

    # ------------------------------------------------------------------ drafts
    def save_draft(self, pid, lang, code):
        self.db.execute(
            "INSERT INTO drafts(problem_id,lang,code,saved_at) VALUES(?,?,?,?) "
            "ON CONFLICT(problem_id,lang) DO UPDATE SET code=excluded.code, saved_at=excluded.saved_at",
            (pid, lang, code, datetime.now().isoformat(timespec="seconds")))
        self.db.commit()

    def load_draft(self, pid, lang):
        row = self.db.execute("SELECT code FROM drafts WHERE problem_id=? AND lang=?",
                              (pid, lang)).fetchone()
        return row["code"] if row else None

    # ------------------------------------------------------------------- XP
    def total_xp(self):
        row = self.db.execute("SELECT COALESCE(SUM(xp),0) t FROM solves").fetchone()
        bonus = self.get("echo_xp", 0)
        return row["t"] + bonus

    def award(self, pid, chapter, difficulty, lang, arc, seconds=0):
        """Records a first solve and returns an XP breakdown for the UI."""
        xpcfg = arc["xp"]
        s = self.session(pid)
        base = xpcfg[difficulty]
        misses = self.attempt_count(pid)
        first_try = misses == 0
        hints = int(s["hints_used"] or 0)
        peeked = bool(s["viz_peeked"])
        declared = json.loads(s["declared"]) if s["declared"] else None

        parts = [{"label": f"{difficulty} problem", "xp": base}]
        total = float(base)

        if first_try:
            add = base * (xpcfg["first_try_multiplier"] - 1)
            parts.append({"label": "First-try bonus", "xp": round(add)})
            total += add

        if hints:
            pen = xpcfg["hint_penalty"][min(hints, len(xpcfg["hint_penalty"])) - 1]
            add = -base * pen
            parts.append({"label": f"Hint tier {hints}", "xp": round(add)})
            total += add

        if peeked:
            add = -base * xpcfg["viz_peek_penalty"]
            parts.append({"label": "Simulation peek", "xp": round(add)})
            total += add

        complexity_ok = 0
        if declared and declared.get("correct"):
            add = base * xpcfg["complexity_bonus"]
            parts.append({"label": "Complexity called correctly", "xp": round(add)})
            total += add
            complexity_ok = 1

        streak = self.streak()
        mult = self.streak_multiplier(streak, xpcfg)
        if mult > 1.0:
            add = total * (mult - 1)
            parts.append({"label": f"Streak ×{mult:.2f} ({streak}d)", "xp": round(add)})
            total += add

        total = max(0, round(total))
        self.db.execute(
            "INSERT INTO solves(problem_id,chapter,difficulty,lang,solved_on,attempts,"
            "first_try,hints_used,viz_peeked,complexity_ok,seconds,xp) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(problem_id) DO NOTHING",
            (pid, chapter, difficulty, lang, _today(), misses + 1,
             int(first_try), hints, int(peeked), complexity_ok, int(seconds), total))
        self.db.commit()
        self._schedule_echo(pid, arc, stage=0)
        self._touch_streak()
        return {"total": total, "parts": parts, "streak": self.streak()}

    def award_echo(self, pid, difficulty, arc):
        """Re-solve of an already-solved problem: partial XP, next interval scheduled."""
        xpcfg = arc["xp"]
        gain = round(xpcfg[difficulty] * xpcfg["echo_multiplier"])
        self.set("echo_xp", self.get("echo_xp", 0) + gain)
        row = self.db.execute("SELECT stage FROM echoes WHERE problem_id=?", (pid,)).fetchone()
        stage = (row["stage"] + 1) if row else 1
        self._schedule_echo(pid, arc, stage=stage)
        self._touch_streak()
        return {"total": gain,
                "parts": [{"label": "Sophon Echo review", "xp": gain}],
                "streak": self.streak()}

    # ------------------------------------------------------------------ echoes
    def _schedule_echo(self, pid, arc, stage):
        sched = arc["echo_schedule_days"]
        if stage >= len(sched):
            self.db.execute("DELETE FROM echoes WHERE problem_id=?", (pid,))
            self.db.commit()
            return
        due = (date.today() + timedelta(days=sched[stage])).isoformat()
        self.db.execute(
            "INSERT INTO echoes(problem_id,stage,due_on,last_on) VALUES(?,?,?,?) "
            "ON CONFLICT(problem_id) DO UPDATE SET stage=excluded.stage, "
            "due_on=excluded.due_on, last_on=excluded.last_on",
            (pid, stage, due, _today()))
        self.db.commit()

    def due_echoes(self, on=None):
        on = on or _today()
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM echoes WHERE due_on<=? ORDER BY due_on", (on,))]

    # ------------------------------------------------------------------ streak
    def _touch_streak(self):
        last = self.get("streak_last")
        cur = self.get("streak_days", 0)
        today = _today()
        if last == today:
            return
        if last and (date.fromisoformat(today) - date.fromisoformat(last)).days == 1:
            cur += 1
        else:
            cur = 1
        self.set("streak_days", cur)
        self.set("streak_last", today)
        self.set("streak_best", max(cur, self.get("streak_best", 0)))

    def streak(self):
        last = self.get("streak_last")
        if not last:
            return 0
        gap = (date.fromisoformat(_today()) - date.fromisoformat(last)).days
        return self.get("streak_days", 0) if gap <= 1 else 0

    @staticmethod
    def streak_multiplier(days, xpcfg):
        if days <= 1:
            return 1.0
        span = xpcfg["streak_days_to_max"]
        top = xpcfg["streak_max_multiplier"]
        return round(min(1.0 + (top - 1.0) * (days - 1) / max(1, span - 1), top), 3)

    # -------------------------------------------------------------------- lore
    def mark_lore(self, pid):
        self.db.execute("INSERT INTO lore(problem_id,seen_on) VALUES(?,?) "
                        "ON CONFLICT(problem_id) DO NOTHING", (pid, _today()))
        self.db.commit()

    def lore_seen(self):
        return {r["problem_id"] for r in self.db.execute("SELECT problem_id FROM lore")}

    # -------------------------------------------------------------------- rank
    @staticmethod
    def rank_for(xp, arc):
        ranks = arc["ranks"]
        cur = ranks[0]
        nxt = None
        for i, r in enumerate(ranks):
            if xp >= r["xp"]:
                cur = r
                nxt = ranks[i + 1] if i + 1 < len(ranks) else None
        span = (nxt["xp"] - cur["xp"]) if nxt else 1
        into = xp - cur["xp"]
        return {
            "name": cur["name"], "insignia": cur["insignia"],
            "next": nxt["name"] if nxt else None,
            "next_at": nxt["xp"] if nxt else None,
            "progress": round(min(1.0, into / span), 4) if nxt else 1.0,
            "to_next": max(0, (nxt["xp"] - xp)) if nxt else 0,
        }

    # ------------------------------------------------------------------- stats
    def calendar(self, days=120):
        rows = self.db.execute(
            "SELECT solved_on d, COUNT(*) n FROM solves GROUP BY solved_on").fetchall()
        by_day = {r["d"]: r["n"] for r in rows}
        today = date.today()
        return [{"date": (today - timedelta(days=i)).isoformat(),
                 "n": by_day.get((today - timedelta(days=i)).isoformat(), 0)}
                for i in range(days - 1, -1, -1)]

    def stats(self):
        rows = self.solve_rows()
        n = len(rows)
        first = sum(r["first_try"] for r in rows)
        times = sorted(r["seconds"] for r in rows if r["seconds"] > 0)
        median = times[len(times) // 2] if times else 0
        by_lang = {}
        for r in rows:
            by_lang[r["lang"]] = by_lang.get(r["lang"], 0) + 1
        return {
            "solved": n,
            "first_try_rate": round(first / n, 3) if n else 0.0,
            "median_seconds": median,
            "by_lang": by_lang,
            "streak": self.streak(),
            "streak_best": self.get("streak_best", 0),
            "no_hint_rate": round(sum(1 for r in rows if not r["hints_used"]) / n, 3) if n else 0.0,
        }

    def close(self):
        self.db.close()
