"""Problems where equality is the wrong question.

Every validator takes (expected, actual, test) and returns truthy on accept.
Shared by both language paths — see compare.compare().
"""
from __future__ import annotations


def encode_decode_roundtrip(expected, actual, test):
    """Any encoding is legal so long as decode inverts it."""
    return list(actual) == list(test.get("in", {}).get("strs", expected))


def serialize_deserialize_roundtrip(expected, actual, test):
    """Any wire format is legal so long as the tree survives the trip."""
    return actual == expected


def topological_order(expected, actual, test):
    """Course Schedule II / Alien Dictionary: many orders are correct."""
    n = test.get("n")
    edges = test.get("edges") or []
    if expected == [] and actual == []:
        return True
    if not isinstance(actual, list):
        return False
    if n is not None:
        if sorted(actual) != list(range(n)):
            return False
    pos = {v: i for i, v in enumerate(actual)}
    if len(pos) != len(actual):
        return False
    for a, b in edges:
        if a not in pos or b not in pos or pos[a] >= pos[b]:
            return False
    return True


def alien_order(expected, actual, test):
    """Any order consistent with every adjacent-word constraint is accepted."""
    words = test.get("in", {}).get("words", [])
    if expected == "":
        return actual == ""
    if not isinstance(actual, str):
        return False
    letters = {c for w in words for c in w}
    if set(actual) != letters or len(set(actual)) != len(actual):
        return False
    rank = {c: i for i, c in enumerate(actual)}
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if rank[x] > rank[y]:
                    return False
                break
        else:
            if len(a) > len(b):
                return False
    return True


def longest_palindrome_substring(expected, actual, test):
    """Any longest palindromic substring is accepted."""
    s = test.get("in", {}).get("s", "")
    if not isinstance(actual, str):
        return False
    return (actual in s
            and actual == actual[::-1]
            and len(actual) == len(expected))


def palindrome_partition_sets(expected, actual, test):
    if not isinstance(actual, list):
        return False
    return {tuple(x) for x in actual} == {tuple(x) for x in expected}


def n_queens_boards(expected, actual, test):
    if not isinstance(actual, list):
        return False
    return {tuple(b) for b in actual} == {tuple(b) for b in expected}


def k_closest_points(expected, actual, test):
    """Ties at the k-th distance make any of them correct.

    The answer must be k of the given points (as a multiset), and its distances
    must be exactly the k smallest distances. Checking only "every returned
    point is within the k-th distance" would accept [2, 2] for distances
    [1, 2, 2] with k = 2 — dropping the nearest point.
    """
    from collections import Counter
    k = test.get("in", {}).get("k", len(expected))
    pts = [tuple(p) for p in test.get("in", {}).get("points", [])]
    if not isinstance(actual, list) or len(actual) != k:
        return False
    try:
        got = [tuple(p) for p in actual]
    except TypeError:
        return False
    if any(len(p) != 2 for p in got) or Counter(got) - Counter(pts):
        return False
    d = lambda p: p[0] * p[0] + p[1] * p[1]
    return sorted(map(d, got)) == sorted(map(d, pts))[:k]


def median_stream(expected, actual, test):
    from compare import float_tol
    return float_tol(expected, actual)


def word_break_any(expected, actual, test):
    return bool(expected) == bool(actual)


VALIDATORS = {
    "encode_decode_roundtrip": encode_decode_roundtrip,
    "serialize_deserialize_roundtrip": serialize_deserialize_roundtrip,
    "topological_order": topological_order,
    "alien_order": alien_order,
    "longest_palindrome_substring": longest_palindrome_substring,
    "palindrome_partition_sets": palindrome_partition_sets,
    "n_queens_boards": n_queens_boards,
    "k_closest_points": k_closest_points,
    "median_stream": median_stream,
    "word_break_any": word_break_any,
}
