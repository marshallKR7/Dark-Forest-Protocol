#!/usr/bin/env python3
"""Compile javaharness/*.java once into build/harness.jar."""
import os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "javaharness"
BUILD = ROOT / "build"
CLASSES = BUILD / "classes"
JAR = BUILD / "harness.jar"


def _jdk_tool(name):
    """JAVA_HOME first, then PATH — resolves javac/jar on any platform."""
    home = os.environ.get("JAVA_HOME")
    if home:
        base = Path(home) / "bin" / name
        for cand in (base, base.with_suffix(".exe")):
            if cand.exists():
                return str(cand)
    found = shutil.which(name)
    if not found:
        sys.exit(f"'{name}' not found. Install a JDK and put it on your PATH "
                 f"(or set JAVA_HOME), then run this again.")
    return found


def build():
    javac, jar = _jdk_tool("javac"), _jdk_tool("jar")
    CLASSES.mkdir(parents=True, exist_ok=True)
    files = sorted(str(p) for p in SRC.glob("*.java"))
    t = time.perf_counter()
    r = subprocess.run([javac, "-encoding", "UTF-8", "-d", str(CLASSES), *files],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("harness compile failed:\n" + r.stderr)
    r = subprocess.run([jar, "cf", str(JAR), "-C", str(CLASSES), "."],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("jar failed:\n" + r.stderr)
    print(f"harness.jar built in {time.perf_counter() - t:.2f}s "
          f"({len(files)} sources, {JAR.stat().st_size} bytes)")
    return JAR


if __name__ == "__main__":
    build()
