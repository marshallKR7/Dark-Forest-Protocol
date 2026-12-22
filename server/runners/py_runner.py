#!/usr/bin/env python3.13
"""Executes a solution against a test suite, one JSON line of result per test.

Runs as a subprocess. stdout is flushed after every test so that a timeout kill
still leaves the parent with the results of the tests that did finish — that is
how judge.py can name the test that hung instead of just reporting "timeout".
"""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # server/, for harness

# Emit UTF-8 no matter the platform locale, so the judge can decode our
# JSON lines reliably on Windows too.
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

import harness  # noqa: E402
from harness import build_arg, serialize, POISONERS, find_tree_node  # noqa: E402


def emit(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def load_solution(path, spec=None):
    """Exec the user's module with the harness names pre-injected.

    LeetCode calls both the graph node and the random-pointer node `Node`, so the
    alias follows the problem: node_class "random" maps it to RandomNode.
    """
    src = open(path, encoding="utf-8").read()
    node = harness.RandomNode if (spec or {}).get("node_class") == "random" else harness.GraphNode
    mod = {
        "__name__": "solution",
        "ListNode": harness.ListNode,
        "TreeNode": harness.TreeNode,
        "GraphNode": harness.GraphNode,
        "Node": node,
        "RandomNode": harness.RandomNode,
        "Optional": __import__("typing").Optional,
        "List": __import__("typing").List,
    }
    exec(compile(src, "solution.py", "exec"), mod)
    return mod


NODE_RETS = {"linked", "tree", "graph", "random_list"}


def ser_ret(spec, value):
    """An empty list/tree is [] in LeetCode's notation, never null."""
    if value is None and spec.get("ret") in NODE_RETS:
        return []
    return serialize(value)


def make_args(spec, test):
    types = spec.get("arg_types", {})
    order = spec.get("args", [])
    raw = test.get("in", {})
    built = {n: build_arg(types.get(n, "raw"), raw.get(n), test) for n in order}
    for name, kind in (spec.get("ref_args") or {}).items():
        if kind == "tree_ref":
            built[name] = find_tree_node(built[spec.get("ref_root", "root")], raw.get(name))
    return [built[n] for n in order]


def run_function(mod, spec, test):
    sol = mod["Solution"]()
    vals = make_args(spec, test)
    fn = getattr(sol, spec["entry"])
    result = fn(*vals)
    probe = spec.get("alias_probe")
    if probe:
        POISONERS[probe](vals[spec.get("alias_probe_arg", 0)])
    return ser_ret(spec, result)


def run_inplace(mod, spec, test):
    sol = mod["Solution"]()
    vals = make_args(spec, test)
    getattr(sol, spec["entry"])(*vals)
    return ser_ret(spec, vals[spec.get("inplace_arg", 0)])


def run_design(mod, spec, test):
    cls_name = spec["design_class"]
    cls = mod[cls_name]
    obj, outs = None, []
    for op, args in zip(test["ops"], test["args"]):
        if op == cls_name:
            obj = cls(*args)
            outs.append(None)
        else:
            outs.append(serialize(getattr(obj, op)(*args)))
    return outs


def run_roundtrip(mod, spec, test):
    """encode->decode style: each step consumes the previous step's output."""
    cls = mod[spec.get("design_class", "Solution")]
    obj = cls()
    val = test["in"][spec["args"][0]]
    for method in spec["chain"]:
        val = getattr(obj, method)(val)
    return ser_ret(spec, val)


RUNNERS = {
    "function": run_function,
    "inplace": run_inplace,
    "design": run_design,
    "roundtrip": run_roundtrip,
}


def main():
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    spec, tests = job["spec"], job["tests"]
    runner = RUNNERS[spec.get("kind", "function")]

    try:
        mod = load_solution(job["code"], spec)
    except BaseException:
        emit({"fatal": "compile", "message": traceback.format_exc(limit=3)})
        return

    for i, test in enumerate(tests):
        t0 = time.perf_counter()
        try:
            value = runner(mod, spec, test)
            emit({"i": i, "ok": True, "v": value,
                  "ms": round((time.perf_counter() - t0) * 1000, 3)})
        except RecursionError:
            emit({"i": i, "ok": False, "err": "RecursionError: maximum recursion depth exceeded"})
        except BaseException as exc:
            tb = traceback.format_exc().strip().splitlines()
            emit({"i": i, "ok": False,
                  "err": f"{type(exc).__name__}: {exc}",
                  "trace": tb[-4:]})


if __name__ == "__main__":
    sys.setrecursionlimit(20000)
    main()
