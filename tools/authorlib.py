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
                  "hints", "complexity", "viz", "viz_input")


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

    if cinematic:
        data["cinematic"] = cinematic

    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    n = sum(1 for p in data["problems"] if p.get("authored"))
    print(f"ch{chapter_no:02d}: {len(missions)} missions applied "
          f"({n}/{len(data['problems'])} authored) -> {path.name}")
