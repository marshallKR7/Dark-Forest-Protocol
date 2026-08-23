"""Result comparison, shared by the Java and Python judges.

Both runners hand back JSON-decoded values, so everything below works on plain
Python primitives. Keeping this in one place is what stops a problem passing in
one language and failing in the other for reasons that have nothing to do with
the solution.
"""
from __future__ import annotations

FLOAT_TOL = 1e-5


def _norm(v):
    """Collapse the int/float distinction JSON round-trips introduce."""
    if isinstance(v, bool):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, (list, tuple)):
        return [_norm(x) for x in v]
    if isinstance(v, dict):
        return {k: _norm(x) for k, x in v.items()}
    return v


def _key(v):
    """Total order over heterogeneous nested values, for order-insensitive compare."""
    if v is None:
        return (0, 0)
    if isinstance(v, bool):
        return (1, int(v))
    if isinstance(v, (int, float)):
        return (2, v)
    if isinstance(v, str):
        return (3, v)
    if isinstance(v, (list, tuple)):
        return (4, tuple(_key(x) for x in v))
    return (5, str(v))


def exact(exp, act):
    return _norm(exp) == _norm(act)


def unordered(exp, act):
    """Top-level order does not matter (Top K Frequent, K Closest Points)."""
    e, a = _norm(exp), _norm(act)
    if not isinstance(e, list) or not isinstance(a, list) or len(e) != len(a):
        return False
    return sorted(e, key=_key) == sorted(a, key=_key)


def unordered_deep(exp, act):
    """Neither the inner nor the outer order matters (3Sum, Subsets, Group Anagrams)."""
    e, a = _norm(exp), _norm(act)
    if not isinstance(e, list) or not isinstance(a, list) or len(e) != len(a):
        return False

    def canon(rows):
        out = []
        for r in rows:
            out.append(sorted(r, key=_key) if isinstance(r, list) else r)
        return sorted(out, key=_key)

    return canon(e) == canon(a)


def float_tol(exp, act):
    e, a = _norm(exp), _norm(act)
    if isinstance(e, list):
        if not isinstance(a, list) or len(e) != len(a):
            return False
        return all(float_tol(x, y) for x, y in zip(e, a))
    if e is None or a is None:
        return e is a
    try:
        return abs(float(e) - float(a)) <= FLOAT_TOL
    except (TypeError, ValueError):
        return False


COMPARATORS = {
    "exact": exact,
    "unordered": unordered,
    "unordered_deep": unordered_deep,
    "float_tol": float_tol,
}


def compare(mode, expected, actual, test=None):
    """mode is a COMPARATORS key or 'custom:<validator name>'."""
    if mode.startswith("custom:"):
        from validators import VALIDATORS
        name = mode.split(":", 1)[1]
        if name not in VALIDATORS:
            raise KeyError(f"unknown validator {name!r}")
        return bool(VALIDATORS[name](expected, actual, test or {}))
    if mode not in COMPARATORS:
        raise KeyError(f"unknown comparator {mode!r}")
    return bool(COMPARATORS[mode](expected, actual))
