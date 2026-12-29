"""Shared plumbing for chapter authoring scripts.

A chapter script declares MISSIONS (content) plus reference/wrong solutions;
apply() merges them into the chapter JSON and writes the solution fixtures that
validate_content.py checks against.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
REF = ROOT / "reference"

CONTENT_FIELDS = ("story", "spec", "starters", "judge", "tests",
                  "hints", "complexity", "viz", "viz_input", "limits")


def _scalar(x):
    return not isinstance(x, (dict, list))


def dump(obj, depth=0):
    """Pretty JSON that stays small.

    json.dumps(indent=2) puts every array element on its own line, so a
    100k-element stress input cost ~1.4 MB and ch01 reached 12 MB. Here a list of
    scalars is written on one line, and so is a long list of short scalar lists
    (an int[][] grid), while dicts and structure keep normal indentation.
    """
    pad, inner = "  " * depth, "  " * (depth + 1)
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        body = ",\n".join(f"{inner}{json.dumps(k)}: {dump(v, depth + 1)}" for k, v in obj.items())
        return "{\n" + body + "\n" + pad + "}"
    if isinstance(obj, list):
        if all(_scalar(x) for x in obj):
            return json.dumps(obj, separators=(",", ":"))
        if len(obj) > 32 and all(isinstance(x, list) and all(_scalar(y) for y in x) for x in obj):
            return json.dumps(obj, separators=(",", ":"))
        body = ",\n".join(f"{inner}{dump(v, depth + 1)}" for v in obj)
        return "[\n" + body + "\n" + pad + "]"
    return json.dumps(obj)


def apply(chapter_no, missions, cinematic=None):
    path = next(CONTENT.glob(f"ch{chapter_no:02d}-*.json"), None)
    if path is None:
        sys.exit(f"no chapter file for chapter {chapter_no}")
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {p["id"]: p for p in data["problems"]}

    unknown = [m["id"] for m in missions if m["id"] not in by_id]
    if unknown:
        sys.exit(f"ids not in chapter {chapter_no}: {unknown}")

    for m in missions:
        target = by_id[m["id"]]
        for field in CONTENT_FIELDS:
            if field in m:
                target[field] = m[field]
        target["authored"] = True

        for lang, ext, sub in (("java", "java", "java"), ("python", "py", "py")):
            code = (m.get("reference") or {}).get(lang)
            if code:
                d = REF / sub
                d.mkdir(parents=True, exist_ok=True)
                (d / f"{m['id']}.{ext}").write_text(code.strip() + "\n", encoding="utf-8")
        wrong = (m.get("wrong") or {}).get("java")
        if wrong:
            d = REF / "wrong" / "java"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{m['id']}.java").write_text(wrong.strip() + "\n", encoding="utf-8")
        if m.get("wrong", {}).get("note"):
            by_id[m["id"]]["wrong_note"] = m["wrong"]["note"]

        # Optional: a correct-but-too-slow Java solution. validate_content.py
        # requires it to time out, which is what actually proves the stress
        # cases enforce the intended complexity.
        slow = (m.get("slow") or {}).get("java")
        if slow:
            d = REF / "slow" / "java"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{m['id']}.java").write_text(slow.strip() + "\n", encoding="utf-8")
            by_id[m["id"]]["slow_note"] = m["slow"].get("note", "")
        else:
            # A mission that drops its slow fixture must not keep the stale note.
            by_id[m["id"]].pop("slow_note", None)
            stale = REF / "slow" / "java" / f"{m['id']}.java"
            if stale.exists():
                stale.unlink()

    if cinematic:
        data["cinematic"] = cinematic

    path.write_text(dump(data) + "\n", encoding="utf-8")
    n = sum(1 for p in data["problems"] if p.get("authored"))
    print(f"ch{chapter_no:02d}: {len(missions)} missions applied "
          f"({n}/{len(data['problems'])} authored) -> {path.name}")
