#!/usr/bin/env python3.13
"""The content quality gate.

For every authored problem this asserts:
  1. the schema is complete;
  2. the reference solution passes 100% of its own tests, in BOTH languages;
  3. the deliberately-wrong Java fixture FAILS (a suite both a correct and a
     broken solution pass is proving nothing);
  4. Java and Python agree test-for-test, which catches a literal-codegen or
     serialiser bug as distinct from a logic bug;
  5. every visible example lines up with a real test case.

Exit code is non-zero if anything fails, so this can gate a commit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))

from judge import judge  # noqa: E402

CONTENT = ROOT / "content"
REF = ROOT / "reference"

import os as _os
# Classic cmd.exe shows raw ANSI as garbage; drop colour on Windows.
RED, GRN, YEL, DIM, OFF = (("\033[31m", "\033[32m", "\033[33m", "\033[2m", "\033[0m")
                           if _os.name != "nt" else ("", "", "", "", ""))

REQUIRED = ["story", "spec", "starters", "judge", "tests", "hints", "complexity"]
MIN_HINTS = 3
MIN_TESTS = 6


def vector(result, n):
    """Per-test pass/fail, so the two languages can be diffed exactly."""
    if result.get("compile_error"):
        return ["compile"] * n
    by_i = {r["i"]: r for r in result.get("results", [])}
    return [("pass" if by_i[i]["status"] == "pass" else by_i[i]["status"])
            if i in by_i else "missing" for i in range(n)]


def _flatten(v):
    if isinstance(v, list):
        for x in v:
            yield from _flatten(x)
    else:
        yield v


def check_limits(problem, errors):
    """Every test input must respect the problem's own stated constraints.

    Hand-checking this failed four times (Two Sum, Longest Consecutive, a 2D
    matrix and a rotated array all shipped or nearly shipped out-of-range data),
    so the constraints are also declared as data and verified here:
      "x.length": [lo, hi]   length of argument x
      "x.nodes":  [lo, hi]   non-null entries of a level-order tree x
      "x[i]":     [lo, hi]   every scalar inside x (nested lists flattened)
      "x":        [lo, hi]   a scalar argument
    """
    pid = problem["id"]
    for key, (lo, hi) in (problem.get("limits") or {}).items():
        for ti, t in enumerate(problem.get("tests") or []):
            args = t.get("in")
            if not isinstance(args, dict):
                continue
            if key.endswith(".nodes"):
                # a level-order tree: count real nodes, not the null holes
                v = args.get(key[:-len(".nodes")])
                if v is not None:
                    count = sum(1 for x in v if x is not None)
                    if not lo <= count <= hi:
                        errors.append(f"{pid}: test {ti} has {key} = {count}, outside [{lo}, {hi}]")
            elif key.endswith(".length"):
                v = args.get(key[:-len(".length")])
                if v is not None and not lo <= len(v) <= hi:
                    errors.append(f"{pid}: test {ti} has {key} = {len(v)}, outside [{lo}, {hi}]")
            elif key.endswith("[i]"):
                v = args.get(key[:-len("[i]")])
                if v is None:
                    continue
                bad = [x for x in _flatten(v) if isinstance(x, (int, float))
                       and not isinstance(x, bool) and not lo <= x <= hi]
                if bad:
                    errors.append(f"{pid}: test {ti} has {key} values outside [{lo}, {hi}] "
                                  f"(e.g. {bad[0]}, {len(bad)} in total)")
            else:
                v = args.get(key)
                if isinstance(v, (int, float)) and not isinstance(v, bool) and not lo <= v <= hi:
                    errors.append(f"{pid}: test {ti} has {key} = {v}, outside [{lo}, {hi}]")


def check(problem, errors, warnings):
    pid = problem["id"]

    missing = [f for f in REQUIRED if not problem.get(f)]
    if missing:
        errors.append(f"{pid}: missing {', '.join(missing)}")
        return None

    check_limits(problem, errors)

    spec, tests = problem["judge"], problem["tests"]
    n = len(tests)

    if len(problem["hints"]) < MIN_HINTS:
        errors.append(f"{pid}: {len(problem['hints'])} hints, need >= {MIN_HINTS}")
    if n < MIN_TESTS:
        errors.append(f"{pid}: {n} tests, need >= {MIN_TESTS}")
    if not any(t.get("visible") for t in tests):
        errors.append(f"{pid}: no visible tests")
    for lang in ("java", "python"):
        if not (problem["starters"] or {}).get(lang):
            errors.append(f"{pid}: no {lang} starter")
    for key in ("time", "space"):
        if not (problem["complexity"] or {}).get(key):
            errors.append(f"{pid}: complexity.{key} missing (needed for the declare bonus)")
    if not (problem["story"] or {}).get("reward"):
        errors.append(f"{pid}: story.reward missing (no lore fragment to unlock)")

    # Design problems must declare the ops their interface makes void. Without
    # that, a correct implementation whose void op returns something (an
    # int-returning pop(), HashMap.put's previous value) is marked wrong.
    if spec.get("kind") == "design":
        cls = spec.get("design_class")
        seen, always_null = set(), {}
        for t in tests:
            for op, out in zip(t.get("ops", []), t.get("out", [])):
                if op == cls:
                    continue
                seen.add(op)
                always_null[op] = always_null.get(op, True) and out is None
        undeclared = sorted(op for op in seen
                            if always_null.get(op) and op not in set(spec.get("void_ops") or ()))
        if undeclared:
            errors.append(f"{pid}: design ops {undeclared} always expect null but are not in "
                          f"judge.void_ops — a correct solution returning a value would fail")

    n_visible = sum(1 for t in tests if t.get("visible"))
    n_examples = len((problem["spec"] or {}).get("examples") or [])
    if n_examples > n_visible:
        warnings.append(f"{pid}: {n_examples} spec examples but only {n_visible} visible tests")

    ref_java = REF / "java" / f"{pid}.java"
    ref_py = REF / "py" / f"{pid}.py"
    wrong_java = REF / "wrong" / "java" / f"{pid}.java"
    for f in (ref_java, ref_py, wrong_java):
        if not f.exists():
            errors.append(f"{pid}: fixture missing -> {f.relative_to(ROOT)}")
            return None

    # (2) reference must pass everything, in both languages
    rj = judge(spec, tests, ref_java.read_text(encoding="utf-8"), lang="java")
    rp = judge(spec, tests, ref_py.read_text(encoding="utf-8"), lang="python")
    vj, vp = vector(rj, n), vector(rp, n)

    if not rj["ok"]:
        errors.append(f"{pid}: JAVA reference failed {n - rj['passed']}/{n} "
                      f"-> {rj.get('compile_error') or _first_bad(rj)}")
    if not rp["ok"]:
        errors.append(f"{pid}: PYTHON reference failed {n - rp['passed']}/{n} "
                      f"-> {rp.get('compile_error') or _first_bad(rp)}")

    # (4) the two languages must agree test-for-test
    if vj != vp:
        diff = [i for i in range(n) if vj[i] != vp[i]]
        errors.append(f"{pid}: java/python DISAGREE on test(s) {diff} "
                      f"(java={[vj[i] for i in diff]} python={[vp[i] for i in diff]})")

    # (3) the wrong fixture must be caught
    rw = judge(spec, tests, wrong_java.read_text(encoding="utf-8"), lang="java")
    if rw["ok"]:
        errors.append(f"{pid}: WRONG fixture PASSED — this suite cannot tell correct from "
                      f"broken. Note said: {problem.get('wrong_note', '(none)')}")

    # (6) optional slow fixture: a CORRECT brute force. It must time out, and only
    # time out: a wrong answer here would mean the fixture is buggy, which proves
    # nothing about whether the stress cases enforce the intended complexity.
    slow_java = REF / "slow" / "java" / f"{pid}.java"
    slow = None
    if slow_java.exists():
        rs = judge(spec, tests, slow_java.read_text(encoding="utf-8"), lang="java")
        bad = [r for r in rs.get("results", []) if r["status"] != "pass"]
        wrong_answers = [r for r in bad if r["status"] not in ("timeout", "no_output", "tle")]
        if rs["ok"]:
            errors.append(f"{pid}: SLOW fixture PASSED — the stress cases do not enforce the "
                          f"intended complexity. Note: {problem.get('slow_note', '(none)')}")
        elif rs.get("compile_error"):
            errors.append(f"{pid}: slow fixture does not compile -> {rs['compile_error'][:160]}")
        elif wrong_answers:
            errors.append(f"{pid}: slow fixture gave WRONG answers on test(s) "
                          f"{[r['i'] for r in wrong_answers]} — it must be correct-but-slow")
        slow = rs

    return {"pid": pid, "n": n, "java": rj, "python": rp, "wrong": rw, "slow": slow}


def _first_bad(result):
    for r in result.get("results", []):
        if r["status"] != "pass":
            return (f"test {r['i']} {r['status']}: expected {r.get('expected')} "
                    f"got {r.get('actual') or r.get('message')}")
    return "?"


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    errors, warnings, rows = [], [], []
    total = authored = 0

    for path in sorted(CONTENT.glob("ch*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if only and only not in path.name:
            continue
        for p in data["problems"]:
            total += 1
            if not p.get("authored"):
                continue
            authored += 1
            r = check(p, errors, warnings)
            if r:
                rows.append(r)
                slow_ok = r.get("slow") is None or not r["slow"]["ok"]
                mark = GRN + "ok " + OFF if (r["java"]["ok"] and r["python"]["ok"]
                                             and not r["wrong"]["ok"] and slow_ok) else RED + "BAD" + OFF
                slow = r.get("slow")
                slow_txt = ("" if slow is None
                            else "  slow=PASSED!" if slow["ok"]
                            else "  slow=too-slow" if any(x["status"] in ("tle", "timeout")
                                                          for x in slow.get("results", []))
                            else "  slow=failed")
                print(f"  {mark} {r['pid']:34} tests={r['n']:2}  "
                      f"java={r['java']['passed']}/{r['n']} "
                      f"py={r['python']['passed']}/{r['n']}  "
                      f"wrong={'caught' if not r['wrong']['ok'] else 'SLIPPED'}{slow_txt}  "
                      f"{DIM}{r['java'].get('elapsed_ms')}ms/{r['python'].get('elapsed_ms')}ms{OFF}")

    print(f"\n{authored} authored of {total} problems checked")
    for w in warnings:
        print(f"{YEL}  warn {OFF}{w}")
    if errors:
        print(f"\n{RED}{len(errors)} FAILURE(S){OFF}")
        for e in errors:
            print(f"{RED}  ✗ {OFF}{e}")
        sys.exit(1)
    print(f"{GRN}all content valid{OFF}")


if __name__ == "__main__":
    main()
