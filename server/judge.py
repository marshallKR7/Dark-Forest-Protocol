"""Runs a solution against a suite and returns a per-test verdict.

Both language paths converge here: they produce JSON-decoded values, and every
comparison happens through compare.compare() so correctness is defined once.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from compare import compare  # noqa: E402
from runners import java_runner  # noqa: E402

def _jdk_tool(name):
    """Resolve a JDK executable cross-platform: JAVA_HOME first, then PATH.

    shutil.which appends the right extension on Windows (javac -> javac.exe), so
    this works on macOS, Linux and Windows without hardcoding any path.
    """
    home = os.environ.get("JAVA_HOME")
    if home:
        base = Path(home) / "bin" / name
        for cand in (base, base.with_suffix(".exe")):
            if cand.exists():
                return str(cand)
    return shutil.which(name)


# The same interpreter that is running the server — correct on every platform,
# and it sidesteps the fact that `python3` on this Mac is a stale 3.8 shim.
PYTHON = sys.executable
JAVAC = _jdk_tool("javac")
JAVA = _jdk_tool("java")
JAR = ROOT / "build" / "harness.jar"
PY_RUNNER = HERE / "runners" / "py_runner.py"

# Force UTF-8 across every subprocess and file boundary. On Windows, text pipes,
# file reads/writes and the JVM all default to the system locale (e.g. cp1252),
# which corrupts or outright crashes on any non-ASCII byte in a solution, a test
# value, or a serialised result. These make the behaviour identical everywhere.
UTF8 = {"encoding": "utf-8", "errors": "replace"}
_CHILD_ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

DEFAULT_TIMEOUT = {"python": 12.0, "java": 20.0}
MAX_SHOWN = 400


def _clip(v):
    s = json.dumps(v, default=str)
    return s if len(s) <= MAX_SHOWN else s[:MAX_SHOWN] + f"… (+{len(s) - MAX_SHOWN} chars)"


def _parse_lines(text):
    out = {}
    fatal = None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "fatal" in rec:
            fatal = rec
        elif "i" in rec:
            out[rec["i"]] = rec
    return out, fatal


def _timeout_for(spec, lang):
    base = DEFAULT_TIMEOUT[lang]
    override = (spec.get("timeout") or {}).get(lang)
    return float(override) if override else base


# --------------------------------------------------------------- python path

def _run_python(spec, tests, code, workdir, timeout):
    code_path = workdir / "solution.py"
    code_path.write_text(code, encoding="utf-8")
    job = workdir / "job.json"
    job.write_text(json.dumps({"spec": spec, "tests": tests, "code": str(code_path)}),
                   encoding="utf-8")
    try:
        p = subprocess.run([PYTHON, str(PY_RUNNER), str(job)],
                           capture_output=True, text=True, timeout=timeout, cwd=workdir,
                           env=_CHILD_ENV, **UTF8)
        return p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b"").decode(errors="replace"), "", True


# ----------------------------------------------------------------- java path

def _run_java(spec, tests, code, workdir, timeout):
    if not JAVAC or not JAVA:
        return ("", "Java toolchain not found. Install a JDK (so that `javac` and "
                "`java` exist), then put it on your PATH or set JAVA_HOME and restart. "
                "Python submissions work without it.", False, True)
    cls = spec["design_class"] if spec.get("kind") in ("design",) else "Solution"
    (workdir / f"{cls}.java").write_text(code, encoding="utf-8")
    spills = {}
    (workdir / "Main.java").write_text(java_runner.generate_main(spec, tests, spills),
                                       encoding="utf-8")
    for fname, body in spills.items():
        (workdir / fname).write_text(body, encoding="utf-8")
    out = workdir / "out"
    out.mkdir(exist_ok=True)

    # -encoding UTF-8 so javac reads the sources we wrote as UTF-8 (it otherwise
    # uses the platform default, i.e. cp1252 on Windows).
    c = subprocess.run(
        [JAVAC, "-nowarn", "-encoding", "UTF-8", "-cp", str(JAR), "-d", str(out),
         str(workdir / f"{cls}.java"), str(workdir / "Main.java")],
        capture_output=True, text=True, timeout=90, **UTF8)
    if c.returncode:
        return "", c.stderr, False, True

    try:
        # -D…encoding=UTF-8 so the JVM emits its stdout/stderr as UTF-8; Java 17
        # otherwise uses the locale charset, which we then mis-decode on Windows.
        p = subprocess.run([JAVA, "-XX:+UseSerialGC", "-Xss64m",
                            "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8",
                            "-Dstderr.encoding=UTF-8",
                            "-cp", f"{JAR}{os.pathsep}{out}", "Main"],
                           capture_output=True, text=True, timeout=timeout, cwd=workdir,
                           **UTF8)
        return p.stdout, p.stderr, False, False
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b"").decode(errors="replace"), "", True, False


# ------------------------------------------------------------------- verdict

def judge(spec, tests, code, lang="java", visible_only=False):
    if lang not in ("java", "python"):
        raise ValueError(f"unsupported language {lang!r}")
    if lang == "java" and not JAR.exists():
        return {"ok": False, "compile_error": "harness.jar missing — run tools/build_harness.py",
                "results": [], "passed": 0, "total": 0}

    suite = [t for t in tests if t.get("visible")] if visible_only else list(tests)
    if not suite:
        suite = list(tests)[:1]

    timeout = _timeout_for(spec, lang)
    workdir = Path(tempfile.mkdtemp(prefix="df150-"))
    started = time.perf_counter()
    try:
        if lang == "python":
            stdout, stderr, timed_out = _run_python(spec, suite, code, workdir, timeout)
            compile_failed = False
        else:
            stdout, stderr, timed_out, compile_failed = _run_java(
                spec, suite, code, workdir, timeout)

        if compile_failed:
            return {"ok": False, "compile_error": _tidy_javac(stderr),
                    "results": [], "passed": 0, "total": len(suite),
                    "lang": lang, "elapsed_ms": round((time.perf_counter() - started) * 1000)}

        records, fatal = _parse_lines(stdout)
        if fatal:
            return {"ok": False, "compile_error": fatal.get("message", "solution failed to load"),
                    "results": [], "passed": 0, "total": len(suite), "lang": lang}

        results, passed = [], 0
        mode = spec.get("compare", "exact")
        for i, test in enumerate(suite):
            rec = records.get(i)
            row = {"i": i, "visible": bool(test.get("visible")),
                   "input": _clip(test.get("in", test.get("ops", {}))),
                   "expected": _clip(test.get("out"))}
            if rec is None:
                row["status"] = "timeout" if timed_out else "no_output"
                row["message"] = (f"exceeded {timeout:g}s — the usual cause is a loop that never "
                                  f"terminates, or a brute force on the stress case"
                                  if timed_out else "produced no result")
                results.append(row)
                continue
            if not rec.get("ok"):
                row["status"] = "error"
                row["message"] = rec.get("err", "runtime error")
                row["trace"] = rec.get("trace")
                results.append(row)
                continue
            actual = rec.get("v")
            try:
                good = compare(mode, test.get("out"), actual, test)
            except Exception as exc:
                good = False
                row["message"] = f"comparator {mode} failed: {exc}"
            row["status"] = "pass" if good else "fail"
            row["actual"] = _clip(actual)
            row["ms"] = rec.get("ms")
            # Per-test time limit. A suite-level timeout cannot separate O(n) from
            # O(n^2) in Java: the JIT runs a brute-force scan over 10^5 elements in
            # ~0.5-1.5 s, comfortably inside any whole-suite budget. Measured per
            # call, the gap is ~100-200x, which a limit can enforce reliably.
            limit = (spec.get("time_limit_ms") or {}).get(lang)
            ms = rec.get("ms")
            if good and limit and isinstance(ms, (int, float)) and ms > limit:
                good = False
                row["status"] = "tle"
                row["message"] = (f"correct, but took {ms:.0f} ms against a {limit} ms limit — "
                                  f"the algorithm is too slow for this input size")
            passed += bool(good)
            results.append(row)

        return {
            "ok": passed == len(suite),
            "compile_error": None,
            "timeout": timed_out,
            "results": results,
            "passed": passed,
            "total": len(suite),
            "lang": lang,
            "stderr": (stderr or "")[-1500:] or None,
            "elapsed_ms": round((time.perf_counter() - started) * 1000),
        }
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def _tidy_javac(err):
    """Strip the temp-dir path noise so the message reads like a compiler error."""
    lines = []
    for ln in (err or "").splitlines():
        if "/df150-" in ln:
            ln = ln.split("/")[-1]
        lines.append(ln)
    return "\n".join(lines[:40]).strip() or "compilation failed"
