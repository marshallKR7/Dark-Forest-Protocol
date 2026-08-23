#!/usr/bin/env python3.13
"""Compile javaharness/*.java once into build/harness.jar."""
import subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "javaharness"
BUILD = ROOT / "build"
CLASSES = BUILD / "classes"
JAR = BUILD / "harness.jar"


def build():
    CLASSES.mkdir(parents=True, exist_ok=True)
    files = sorted(str(p) for p in SRC.glob("*.java"))
    t = time.perf_counter()
    r = subprocess.run(["/usr/bin/javac", "-d", str(CLASSES), *files],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("harness compile failed:\n" + r.stderr)
    r = subprocess.run(["/usr/bin/jar", "cf", str(JAR), "-C", str(CLASSES), "."],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("jar failed:\n" + r.stderr)
    print(f"harness.jar built in {time.perf_counter() - t:.2f}s "
          f"({len(files)} sources, {JAR.stat().st_size} bytes)")
    return JAR


if __name__ == "__main__":
    build()
