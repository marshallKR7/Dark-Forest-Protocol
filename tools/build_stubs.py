#!/usr/bin/env python3.13
"""Generate content/chNN-*.json from tools/nc150.json + content/arc.json.

Never overwrites authored content: a chapter file that already exists is merged,
keeping every authored problem and only adding problems that are missing.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NC = json.loads((ROOT / "tools" / "nc150.json").read_text(encoding="utf-8"))
ARC = json.loads((ROOT / "content" / "arc.json").read_text(encoding="utf-8"))


def slug(text):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-")


def leet_slug(url):
    m = re.search(r"leetcode\.com/problems/([^/?#]+)", url or "")
    return m.group(1) if m else None


def neet_slug(url):
    m = re.search(r"neetcode\.io/problems/([^/?#]+)", url or "")
    return m.group(1) if m else None


def main():
    topics = {c["topic"]: c for c in ARC["chapters"]}
    missing = set(NC) - set(topics)
    if missing:
        sys.exit(f"arc.json is missing topics present in the dataset: {missing}")

    total = written = kept = 0
    for topic, problems in NC.items():
        ch = topics[topic]
        path = ROOT / "content" / f"ch{ch['n']:02d}-{slug(topic)}.json"

        authored = {}
        if path.exists():
            for p in json.loads(path.read_text(encoding="utf-8")).get("problems", []):
                authored[p["id"]] = p

        out = []
        for order, (title, meta) in enumerate(problems.items(), 1):
            pid = leet_slug(meta["url"]) or slug(title)
            total += 1
            if pid in authored:
                prev = authored[pid]
                prev["order"] = order          # keep authored, refresh position
                out.append(prev)
                kept += 1
                continue
            out.append({
                "id": pid,
                "title": title,
                "difficulty": meta["difficulty"],
                "order": order,
                "leetcode": meta["url"],
                "neetcode": (meta.get("nurl") or "").split("?")[0],
                "neetcode_slug": neet_slug(meta.get("nurl")),
                "authored": False,
                "viz": ch["viz"],
            })

        path.write_text(json.dumps({
            "chapter": ch["n"],
            "topic": topic,
            "codename": ch["codename"],
            "hook": ch["hook"],
            "viz": ch["viz"],
            "problems": out,
        }, indent=2) + "\n")
        written += 1
        n_auth = sum(1 for p in out if p.get("authored"))
        print(f"ch{ch['n']:02d} {topic:28} {len(out):3} problems  ({n_auth} authored)")

    print(f"\n{written} chapter files, {total} problems, {kept} authored records preserved")
    if total != 150:
        sys.exit(f"expected 150 problems, produced {total}")


if __name__ == "__main__":
    main()
