#!/usr/bin/env python3
"""Chapter 16 — BROADCAST ERA, all 6 missions (Intervals).

Every expected output comes from a sweep that is cross-checked against a brute
force over integer points on random small inputs: paint every covered point,
try every subset of intervals to keep, count the meetings live at every
instant, and scan every interval for every query.

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import heapq
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(16)


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def merge(intervals):
    out = []
    for a, b in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def merge_brute(intervals):
    """Paint covered points; touching intervals share an endpoint, so they join."""
    if not intervals:
        return []
    lo, hi = min(a for a, _ in intervals), max(b for _, b in intervals)
    # Work on doubled coordinates so a point-interval [x, x] still paints something.
    cover = [False] * (2 * (hi - lo) + 1)
    for a, b in intervals:
        for x in range(2 * (a - lo), 2 * (b - lo) + 1):
            cover[x] = True
    out, start = [], None
    for x, c in enumerate(cover + [False]):
        if c and start is None:
            start = x
        elif not c and start is not None:
            out.append([start // 2 + lo, (x - 1) // 2 + lo])
            start = None
    return out


def insert(intervals, new):
    out, i, n = [], 0, len(intervals)
    a, b = new
    while i < n and intervals[i][1] < a:
        out.append(list(intervals[i]))
        i += 1
    while i < n and intervals[i][0] <= b:
        a, b = min(a, intervals[i][0]), max(b, intervals[i][1])
        i += 1
    out.append([a, b])
    out += [list(x) for x in intervals[i:]]
    return out


def erase_overlaps(intervals):
    count, end = 0, None
    for a, b in sorted(intervals, key=lambda x: x[1]):
        if end is not None and a < end:
            count += 1
        else:
            end = b
    return count


def erase_brute(intervals):
    n = len(intervals)
    for keep in range(n, 0, -1):
        for combo in itertools.combinations(sorted(intervals), keep):
            if all(combo[i][1] <= combo[i + 1][0] for i in range(keep - 1)):
                return n - keep
    return n


def can_attend(intervals):
    s = sorted(intervals)
    return all(s[i][1] <= s[i + 1][0] for i in range(len(s) - 1))


def can_attend_brute(intervals):
    return all(not (a1 < b2 and a2 < b1)
               for (a1, b1), (a2, b2) in itertools.combinations(intervals, 2))


def min_rooms(intervals):
    ends = []
    for a, b in sorted(intervals):
        if ends and ends[0] <= a:
            heapq.heapreplace(ends, b)
        else:
            heapq.heappush(ends, b)
    return len(ends)


def min_rooms_brute(intervals):
    """Most meetings live at any instant; [a, b) so a meeting ending at t frees its room."""
    times = sorted({x for iv in intervals for x in iv})
    return max(sum(1 for a, b in intervals if a <= tt < b) for tt in times)


def min_interval(intervals, queries):
    ivs = sorted(intervals)
    order = sorted(range(len(queries)), key=lambda j: queries[j])
    out = [-1] * len(queries)
    heap, i = [], 0
    for j in order:
        q = queries[j]
        while i < len(ivs) and ivs[i][0] <= q:
            a, b = ivs[i]
            heapq.heappush(heap, (b - a + 1, b))
            i += 1
        while heap and heap[0][1] < q:
            heapq.heappop(heap)
        if heap:
            out[j] = heap[0][0]
    return out


def min_interval_brute(intervals, queries):
    return [min((b - a + 1 for a, b in intervals if a <= q <= b), default=-1) for q in queries]


# ============================================================= generators

def rand_intervals(n, lo, hi, maxlen, zero_len=True):
    out = []
    for _ in range(n):
        a = rng.randint(lo, hi)
        b = min(hi, a + rng.randint(0 if zero_len else 1, maxlen))
        if not zero_len and b == a:
            b = a + 1
        out.append([a, b])
    return out


def disjoint_sorted(n, lo, gap, maxlen):
    """Sorted, pairwise disjoint intervals (Insert Interval's precondition)."""
    out, x = [], lo
    for _ in range(n):
        a = x + rng.randint(1, gap)
        b = a + rng.randint(0, maxlen)
        out.append([a, b])
        x = b
    return out


def meetings(n, hi, maxlen):
    out = []
    for _ in range(n):
        a = rng.randint(0, hi - 1)
        out.append([a, min(hi, a + rng.randint(1, maxlen))])
    return out


# ============================================================ self-checks

def _selfcheck():
    for _ in range(500):
        ivs = rand_intervals(rng.randint(1, 7), 0, 20, 6)
        assert merge(ivs) == merge_brute(ivs), ivs

        base = merge(rand_intervals(rng.randint(0, 6), 0, 30, 5))
        # merge() can leave touching neighbours only if they overlap; Insert needs strict gaps.
        base = [iv for k, iv in enumerate(base) if k == 0 or iv[0] > base[k - 1][1]]
        new = rand_intervals(1, 0, 30, 8)[0]
        assert insert(base, new) == merge(base + [new]), (base, new)

        ov = rand_intervals(rng.randint(1, 8), -10, 10, 6, zero_len=False)
        assert erase_overlaps(ov) == erase_brute(ov), ov

        ms = meetings(rng.randint(1, 8), 20, 6)
        assert can_attend(ms) == can_attend_brute(ms)
        assert min_rooms(ms) == min_rooms_brute(ms), ms

        qi = rand_intervals(rng.randint(1, 8), 1, 30, 8)
        qs = [rng.randint(1, 32) for _ in range(rng.randint(1, 8))]
        assert min_interval(qi, qs) == min_interval_brute(qi, qs)
    print("self-checks ok")


_selfcheck()


# ================================================================== missions

IN_EX2 = ([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8])


def big_insert(n):
    ivs = disjoint_sorted(n, 0, 5, 4)
    a = rng.randint(0, ivs[-1][1])
    return ivs, [a, min(100000, a + rng.randint(0, 2000))]


M_INSERT = {
 "id": "insert-interval",
 "limits": {"intervals.length": [0, 10000], "intervals[i]": [0, 100000], "newInterval[i]": [0, 100000]},
 "story": {
   "title": "A New Window",
   "brief": "<p>The nearest living star amplifies a signal only during certain windows, and "
            "the radio astronomers keep them in a schedule: sorted by start time, no two "
            "overlapping. Each window is <code>[start, end]</code>.</p>"
            "<p>A fresh observation predicts one more window. Insert it so the schedule "
            "stays sorted and free of overlaps, merging it with any windows it overlaps or "
            "touches — two windows that share an endpoint run together.</p>",
   "directive": "Insert newInterval into the sorted intervals, merging where needed.",
   "reward": "The new window bridges two old ones into a single long stretch — the longest "
             "uninterrupted band the star has offered since anyone started watching."
 },
 "spec": {
   "statement": "<p>You are given an array of non-overlapping intervals <code>intervals</code> "
                "where <code>intervals[i] = [start<sub>i</sub>, end<sub>i</sub>]</code> represent "
                "the start and the end of the <code>i<sup>th</sup></code> interval and "
                "<code>intervals</code> is sorted in ascending order by "
                "<code>start<sub>i</sub></code>. You are also given an interval "
                "<code>newInterval = [start, end]</code> that represents the start and end of "
                "another interval.</p>"
                "<p>Insert <code>newInterval</code> into <code>intervals</code> such that "
                "<code>intervals</code> is still sorted in ascending order by "
                "<code>start<sub>i</sub></code> and <code>intervals</code> still does not have "
                "any overlapping intervals (merge overlapping intervals if necessary).</p>"
                "<p>Return <code>intervals</code> <em>after the insertion</em>.</p>",
   "examples": [
     {"input": "intervals = [[1,3],[6,9]], newInterval = [2,5]", "output": "[[1,5],[6,9]]", "explain": None},
     {"input": "intervals = [[1,2],[3,5],[6,7],[8,10],[12,16]], newInterval = [4,8]",
      "output": "[[1,2],[3,10],[12,16]]",
      "explain": "The new interval [4,8] overlaps with [3,5],[6,7],[8,10]."},
   ],
   "constraints": ["0 <= intervals.length <= 10^4", "intervals[i].length == 2",
                   "0 <= start_i <= end_i <= 10^5",
                   "intervals is sorted by start_i in ascending order.",
                   "newInterval.length == 2", "0 <= start <= end <= 10^5"],
 },
 "starters": {
   "java": "class Solution {\n    public int[][] insert(int[][] intervals, int[] newInterval) {\n        \n    }\n}",
   "python": "class Solution:\n    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "insert", "args": ["intervals", "newInterval"],
           "arg_types": {"intervals": "int[][]", "newInterval": "int[]"}, "compare": "exact"},
 "tests": [t({"intervals": iv, "newInterval": nw}, insert(iv, nw), vis) for (iv, nw), vis in [
     (([[1, 3], [6, 9]], [2, 5]), True), (IN_EX2, True),
     (([], [5, 7]), False), (([[1, 5]], [2, 3]), False), (([[1, 5]], [6, 8]), False),
     (([[1, 5]], [0, 0]), False), (([[1, 5]], [5, 7]), False), (([[1, 5]], [0, 1]), False),
     (([[3, 5], [12, 15]], [6, 6]), False), (([[1, 2], [4, 5]], [2, 4]), False),
     (([[1, 2], [3, 4], [5, 6]], [0, 10]), False),
     *[(big_insert(n), False) for n in (10, 100, 1000)],
     (big_insert(10000), False), (big_insert(10000), False)]],
 "hints": [
   "The schedule splits into three runs: windows that end before the new one starts (copy "
   "them), windows that overlap it (absorb them), and windows that start after it ends "
   "(copy them).",
   "Overlap includes touching: [1, 5] and [5, 7] share the instant 5, so they merge. While "
   "a window's start is <= the new end, widen the new window to min of starts and max of "
   "ends.",
   "i = 0; while i < n and intervals[i][1] < new[0]: output it. While i < n and "
   "intervals[i][0] <= new[1]: new = [min(...), max(...)]. Output new, then the rest. O(n) "
   "time — no sorting needed.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n) for the output"},
 "viz": "intervals", "viz_input": {"mode": "insert", "intervals": IN_EX2[0], "new": IN_EX2[1]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[][] insert(int[][] intervals, int[] newInterval) {
        List<int[]> out = new ArrayList<>();
        int i = 0, n = intervals.length;
        int a = newInterval[0], b = newInterval[1];
        while (i < n && intervals[i][1] < a) out.add(intervals[i++]);
        while (i < n && intervals[i][0] <= b) {
            a = Math.min(a, intervals[i][0]);
            b = Math.max(b, intervals[i][1]);
            i++;
        }
        out.add(new int[]{a, b});
        while (i < n) out.add(intervals[i++]);
        return out.toArray(new int[0][]);
    }
}""",
   "python": """class Solution:
    def insert(self, intervals, newInterval):
        out = []
        for i, (a, b) in enumerate(intervals):
            if newInterval[1] < a:
                out.append(newInterval)
                return out + intervals[i:]
            if b < newInterval[0]:
                out.append([a, b])
            else:
                newInterval = [min(a, newInterval[0]), max(b, newInterval[1])]
        out.append(newInterval)
        return out""",
 },
 "wrong": {
   "note": "Treats windows that only touch ([1, 5] and [5, 7]) as separate, so they are "
           "never merged.",
   "java": """import java.util.*;

class Solution {
    public int[][] insert(int[][] intervals, int[] newInterval) {
        List<int[]> out = new ArrayList<>();
        int i = 0, n = intervals.length;
        int a = newInterval[0], b = newInterval[1];
        while (i < n && intervals[i][1] <= a) out.add(intervals[i++]);
        while (i < n && intervals[i][0] < b) {
            a = Math.min(a, intervals[i][0]);
            b = Math.max(b, intervals[i][1]);
            i++;
        }
        out.add(new int[]{a, b});
        while (i < n) out.add(intervals[i++]);
        return out.toArray(new int[0][]);
    }
}""",
 },
}

MG_EX1 = [[1, 3], [2, 6], [8, 10], [15, 18]]

M_MERGE = {
 "id": "merge-intervals",
 "limits": {"intervals.length": [1, 10000], "intervals[i]": [0, 10000]},
 "story": {
   "title": "Raw Predictions",
   "brief": "<p>Three observatories on three moons each predict the star's amplification "
            "windows, and their lists arrive jumbled together in no particular order. Many "
            "predictions overlap; some are nested inside others.</p>"
            "<p>Merge every group of overlapping windows (touching counts) into one, and "
            "return the clean set of windows that covers exactly the same time. Any order is "
            "fine.</p>",
   "directive": "Merge all overlapping intervals and return the non-overlapping result.",
   "reward": "Four hundred raw predictions collapse into thirty-one windows. The observatories "
             "agreed far more than their lists suggested."
 },
 "spec": {
   "statement": "<p>Given an array of <code>intervals</code> where <code>intervals[i] = "
                "[start<sub>i</sub>, end<sub>i</sub>]</code>, merge all overlapping intervals, "
                "and return <em>an array of the non-overlapping intervals that cover all the "
                "intervals in the input</em>. Any order of the result is accepted.</p>",
   "examples": [
     {"input": "intervals = [[1,3],[2,6],[8,10],[15,18]]", "output": "[[1,6],[8,10],[15,18]]",
      "explain": "Since intervals [1,3] and [2,6] overlap, merge them into [1,6]."},
     {"input": "intervals = [[1,4],[4,5]]", "output": "[[1,5]]",
      "explain": "Intervals [1,4] and [4,5] are considered overlapping."},
   ],
   "constraints": ["1 <= intervals.length <= 10^4", "intervals[i].length == 2",
                   "0 <= start_i <= end_i <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int[][] merge(int[][] intervals) {\n        \n    }\n}",
   "python": "class Solution:\n    def merge(self, intervals: List[List[int]]) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "merge", "args": ["intervals"], "arg_types": {"intervals": "int[][]"},
           "compare": "unordered"},
 "tests": [t({"intervals": iv}, merge(iv), vis) for iv, vis in [
     (MG_EX1, True), ([[1, 4], [4, 5]], True), ([[1, 4], [0, 4]], False), ([[1, 4], [2, 3]], False),
     ([[5, 5]], False), ([[2, 3], [4, 5], [6, 7], [8, 9], [1, 10]], False), ([[1, 4], [0, 0]], False),
     ([[1, 3], [3, 3], [3, 5]], False),
     *[(rand_intervals(n, 0, hi, ml), False) for n, hi, ml in ((8, 30, 5), (50, 500, 20), (1000, 10000, 15))],
     (rand_intervals(10000, 0, 10000, 3), False), (sorted(rand_intervals(10000, 0, 10000, 2)), False),
     ([[7, 9]] * 10000, False)]],
 "hints": [
   "Two windows can only merge if nothing lies between them in start order — but the input "
   "is not sorted. Comparing each window with every other is O(n²).",
   "Sort by start. Now every window that overlaps the current merged block is next to it: "
   "walk the list, and either extend the last merged block or start a new one.",
   "Sort; for [a, b]: if out is non-empty and a <= out[-1][1] (touching counts), set "
   "out[-1][1] = max(out[-1][1], b); else append [a, b]. O(n log n) time, O(n) space.",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(n)"},
 "viz": "intervals", "viz_input": {"mode": "merge", "intervals": [[8, 10], [1, 3], [15, 18], [2, 6], [9, 12]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[][] merge(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        List<int[]> out = new ArrayList<>();
        for (int[] iv : s) {
            if (!out.isEmpty() && iv[0] <= out.get(out.size() - 1)[1])
                out.get(out.size() - 1)[1] = Math.max(out.get(out.size() - 1)[1], iv[1]);
            else
                out.add(new int[]{iv[0], iv[1]});
        }
        return out.toArray(new int[0][]);
    }
}""",
   "python": """class Solution:
    def merge(self, intervals):
        out = []
        for a, b in sorted(intervals, key=lambda iv: iv[0]):
            if out and a <= out[-1][1]:
                out[-1][1] = max(out[-1][1], b)
            else:
                out.append([a, b])
        return out""",
 },
 "wrong": {
   "note": "Never sorts — it merges only neighbours in input order, which works for already "
           "sorted lists and nothing else.",
   "java": """import java.util.*;

class Solution {
    public int[][] merge(int[][] intervals) {
        List<int[]> out = new ArrayList<>();
        for (int[] iv : intervals) {
            if (!out.isEmpty() && iv[0] <= out.get(out.size() - 1)[1])
                out.get(out.size() - 1)[1] = Math.max(out.get(out.size() - 1)[1], iv[1]);
            else
                out.add(new int[]{iv[0], iv[1]});
        }
        return out.toArray(new int[0][]);
    }
}""",
 },
}

M_ERASE = {
 "id": "non-overlapping-intervals",
 "limits": {"intervals.length": [1, 100000], "intervals[i]": [-50000, 50000]},
 "story": {
   "title": "Clearing the Schedule",
   "brief": "<p>Every crew on the far moons has requested transmission time, and the requests "
            "overlap. Only one transmission can use the band at a time; two requests that "
            "merely touch — one ending exactly when the next starts — can both run.</p>"
            "<p>Cancel as few requests as possible so that the rest never overlap. How many "
            "must go?</p>",
   "directive": "Return the minimum number of intervals to remove so the rest do not overlap.",
   "reward": "Only one request had to be cancelled — the long one that blocked three short "
             "ones. Nobody argues; the arithmetic is plain."
 },
 "spec": {
   "statement": "<p>Given an array of intervals <code>intervals</code> where <code>intervals[i] "
                "= [start<sub>i</sub>, end<sub>i</sub>]</code>, return <em>the minimum number "
                "of intervals you need to remove to make the rest of the intervals "
                "non-overlapping</em>.</p>"
                "<p><strong>Note</strong> that intervals which only touch at a point are "
                "<strong>non-overlapping</strong>. For example, <code>[1, 2]</code> and "
                "<code>[2, 3]</code> are non-overlapping.</p>",
   "examples": [
     {"input": "intervals = [[1,2],[2,3],[3,4],[1,3]]", "output": "1",
      "explain": "[1,3] can be removed and the rest of the intervals are non-overlapping."},
     {"input": "intervals = [[1,2],[1,2],[1,2]]", "output": "2",
      "explain": "You need to remove two [1,2] to make the rest of the intervals non-overlapping."},
     {"input": "intervals = [[1,2],[2,3]]", "output": "0",
      "explain": "You don't need to remove any of the intervals since they're already non-overlapping."},
   ],
   "constraints": ["1 <= intervals.length <= 10^5", "intervals[i].length == 2",
                   "-5 * 10^4 <= start_i < end_i <= 5 * 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int eraseOverlapIntervals(int[][] intervals) {\n        \n    }\n}",
   "python": "class Solution:\n    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "eraseOverlapIntervals", "args": ["intervals"],
           "arg_types": {"intervals": "int[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"intervals": iv}, erase_overlaps(iv), vis) for iv, vis in [
     ([[1, 2], [2, 3], [3, 4], [1, 3]], True), ([[1, 2], [1, 2], [1, 2]], True), ([[1, 2], [2, 3]], True),
     ([[1, 100], [2, 3], [4, 5]], False), ([[0, 2], [1, 3], [2, 4], [3, 5], [4, 6]], False),
     ([[-50000, 50000]], False), ([[1, 5], [2, 3], [3, 4], [4, 6]], False),
     *[(rand_intervals(n, -50, 50, ml, zero_len=False), False) for n, ml in ((8, 10), (60, 15), (500, 30))],
     (rand_intervals(100000, -50000, 49999, 100, zero_len=False), False),
     (rand_intervals(20000, -50000, 49999, 5000, zero_len=False), False),
     ([[i, i + 1] for i in range(-10000, 10000)], False)]],
 "hints": [
   "Keeping as many requests as possible is the same as removing as few as possible. Which "
   "request should you keep first? Not the earliest-starting one — a long early request can "
   "block many short ones.",
   "Keep the request that ENDS earliest: it leaves the most room for everything after it, "
   "and any optimal schedule can be rearranged to start with it. Then repeat with what "
   "does not overlap it.",
   "Sort by end; end = -infinity; for [a, b]: if a >= end, keep it (end = b); else count "
   "a removal. O(n log n). (Sorting by start also works if, on an overlap, you keep the "
   "interval with the smaller end.) A DP over pairs is O(n²).",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(1) beyond sorting"},
 "viz": "intervals", "viz_input": {"mode": "erase", "intervals": [[1, 10], [2, 3], [4, 5], [3, 6], [6, 8], [9, 11]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[1], y[1]));
        int removed = 0;
        long end = Long.MIN_VALUE;
        for (int[] iv : s) {
            if (iv[0] >= end) end = iv[1];
            else removed++;
        }
        return removed;
    }
}""",
   "python": """class Solution:
    def eraseOverlapIntervals(self, intervals):
        intervals = sorted(intervals)
        removed, prev_end = 0, intervals[0][1]
        for a, b in intervals[1:]:
            if a >= prev_end:
                prev_end = b
            else:
                removed += 1
                prev_end = min(prev_end, b)
        return removed""",
 },
 "wrong": {
   "note": "Sorts by start and, on every overlap, keeps the request it already had — so a "
           "long early request survives and knocks out every short one after it.",
   "java": """import java.util.*;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        int removed = 0, end = s[0][1];
        for (int i = 1; i < s.length; i++) {
            if (s[i][0] >= end) end = s[i][1];
            else removed++;
        }
        return removed;
    }
}""",
 },
 "slow": {
   "note": "Correct, but a longest-chain DP that compares every pair of intervals: O(n²).",
   "java": """import java.util.*;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        int n = intervals.length;
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[1], y[1]));
        int[] keep = new int[n];
        int best = 0;
        for (int i = 0; i < n; i++) {
            keep[i] = 1;
            for (int j = 0; j < i; j++)
                if (s[j][1] <= s[i][0]) keep[i] = Math.max(keep[i], keep[j] + 1);
            best = Math.max(best, keep[i]);
        }
        return n - best;
    }
}""",
 },
}

MR_EX1 = [[0, 30], [5, 10], [15, 20]]

M_ROOMS = {
 "id": "meeting-rooms",
 "limits": {"intervals.length": [0, 10000], "intervals[i]": [0, 1000000]},
 "story": {
   "title": "One Antenna",
   "brief": "<p>The far moon has exactly one dish that can reach the star's band. Each "
            "transmission booking is a time slot <code>[start, end]</code>; the dish can "
            "serve one at a time, and a booking that starts exactly when another ends is "
            "fine.</p>"
            "<p>Can the single dish serve every booking?</p>",
   "directive": "Return true if a person could attend all meetings.",
   "reward": "It cannot. Two bookings collide in the second week — and the next question "
             "writes itself."
 },
 "spec": {
   "statement": "<p>Given an array of meeting time intervals <code>intervals</code> where "
                "<code>intervals[i] = [start<sub>i</sub>, end<sub>i</sub>]</code>, determine if "
                "a person could attend all meetings. A meeting that starts exactly when "
                "another ends does not conflict with it.</p>",
   "examples": [
     {"input": "intervals = [[0,30],[5,10],[15,20]]", "output": "false",
      "explain": "[0,30] overlaps both other meetings."},
     {"input": "intervals = [[7,10],[2,4]]", "output": "true", "explain": None},
   ],
   "constraints": ["0 <= intervals.length <= 10^4", "intervals[i].length == 2",
                   "0 <= start_i < end_i <= 10^6"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean canAttendMeetings(int[][] intervals) {\n        \n    }\n}",
   "python": "class Solution:\n    def canAttendMeetings(self, intervals: List[List[int]]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "canAttendMeetings", "args": ["intervals"],
           "arg_types": {"intervals": "int[][]"}, "compare": "exact"},
 "tests": [t({"intervals": iv}, can_attend(iv), vis) for iv, vis in [
     (MR_EX1, True), ([[7, 10], [2, 4]], True), ([], False), ([[1, 5], [5, 10]], False),
     ([[5, 10], [1, 5]], False), ([[1, 5], [4, 10]], False), ([[9, 10], [4, 9], [4, 17]], False),
     ([[13, 15], [1, 13]], False), ([[0, 1000000]], False),
     *[(meetings(n, hi, ml), False) for n, hi, ml in ((5, 100, 10), (30, 10000, 50), (200, 10**6, 1000))],
     ([[i * 100, i * 100 + 100] for i in range(10000)][::-1], False),
     ([[i * 100, i * 100 + 100] for i in range(9999)] + [[123450, 123460]], False),
     (meetings(10000, 10**6, 3), False)]],
 "hints": [
   "Comparing every pair of meetings works but is O(n²). If the meetings were in order of "
   "start time, where could a conflict possibly be?",
   "After sorting by start, a meeting can only clash with the one right before it — any "
   "earlier meeting that reaches this far would also clash with that previous one.",
   "Sort by start; return false if any intervals[i][0] < intervals[i - 1][1]; otherwise "
   "true. Equal end and start is allowed. O(n log n).",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(1) beyond sorting"},
 "viz": "intervals", "viz_input": {"mode": "rooms", "intervals": [[15, 20], [0, 5], [5, 10], [8, 14]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean canAttendMeetings(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        for (int i = 1; i < s.length; i++)
            if (s[i][0] < s[i - 1][1]) return false;
        return true;
    }
}""",
   "python": """class Solution:
    def canAttendMeetings(self, intervals):
        intervals = sorted(intervals)
        return all(intervals[i][0] >= intervals[i - 1][1] for i in range(1, len(intervals)))""",
 },
 "wrong": {
   "note": "Checks each meeting only against the one listed before it, without sorting "
           "first — so [[7,10],[2,4]] looks like a clash.",
   "java": """class Solution {
    public boolean canAttendMeetings(int[][] intervals) {
        for (int i = 1; i < intervals.length; i++)
            if (intervals[i][0] < intervals[i - 1][1]) return false;
        return true;
    }
}""",
 },
}

M_ROOMS2 = {
 "id": "meeting-rooms-ii",
 "limits": {"intervals.length": [1, 10000], "intervals[i]": [0, 1000000]},
 "story": {
   "title": "How Many Dishes",
   "brief": "<p>One dish is not enough, so the engineers will build more — but every dish "
            "costs a season of metal. A dish freed at the end of one booking can take a "
            "booking that starts at that same moment.</p>"
            "<p>Given all the bookings, what is the smallest number of dishes that can serve "
            "every one of them?</p>",
   "directive": "Return the minimum number of conference rooms required.",
   "reward": "Three dishes. The engineers had planned for five; two seasons of metal go back "
             "into the greenhouses."
 },
 "spec": {
   "statement": "<p>Given an array of meeting time intervals <code>intervals</code> where "
                "<code>intervals[i] = [start<sub>i</sub>, end<sub>i</sub>]</code>, return "
                "<em>the minimum number of conference rooms required</em>. A room freed when "
                "one meeting ends can host a meeting that starts at that same time.</p>",
   "examples": [
     {"input": "intervals = [[0,30],[5,10],[15,20]]", "output": "2", "explain": None},
     {"input": "intervals = [[7,10],[2,4]]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= intervals.length <= 10^4", "0 <= start_i < end_i <= 10^6"],
 },
 "starters": {
   "java": "class Solution {\n    public int minMeetingRooms(int[][] intervals) {\n        \n    }\n}",
   "python": "class Solution:\n    def minMeetingRooms(self, intervals: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "minMeetingRooms", "args": ["intervals"],
           "arg_types": {"intervals": "int[][]"}, "compare": "exact"},
 "tests": [t({"intervals": iv}, min_rooms(iv), vis) for iv, vis in [
     (MR_EX1, True), ([[7, 10], [2, 4]], True), ([[1, 3], [2, 5], [4, 6]], False),
     ([[1, 10], [10, 20]], False), ([[1, 5], [2, 6], [3, 7]], False), ([[5, 8], [6, 8]], False),
     ([[0, 10], [1, 2], [3, 4], [5, 6], [7, 8]], False), ([[2, 11], [6, 16], [11, 16]], False),
     *[(meetings(n, hi, ml), False) for n, hi, ml in ((6, 30, 10), (40, 200, 40), (500, 10000, 300))],
     (meetings(10000, 10**6, 1000), False), (meetings(10000, 10**6, 200000), False),
     ([[i, 10**6] for i in range(10000)], False), ([[i, i + 1] for i in range(10000)], False)]],
 "hints": [
   "Assigning a new room every time a meeting overlaps the PREVIOUS one overcounts: "
   "[1,3], [2,5], [4,6] needs only two rooms, because the first room is free again at 3.",
   "Process meetings in order of start time and keep the end times of the rooms in use. A "
   "new meeting can reuse the room that frees up soonest — if that room is free by the time "
   "it starts.",
   "Sort by start; min-heap of end times. For [a, b]: if heap and heap.min <= a, pop it; "
   "push b. The answer is the heap's size at the end. O(n log n). (Or sort starts and ends "
   "separately and sweep with two pointers.)",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(n)"},
 "viz": "intervals", "viz_input": {"mode": "rooms2", "intervals": [[0, 30], [5, 10], [15, 20], [12, 25], [26, 29]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int minMeetingRooms(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        PriorityQueue<Integer> ends = new PriorityQueue<>();
        for (int[] iv : s) {
            if (!ends.isEmpty() && ends.peek() <= iv[0]) ends.poll();
            ends.add(iv[1]);
        }
        return ends.size();
    }
}""",
   "python": """class Solution:
    def minMeetingRooms(self, intervals):
        starts = sorted(a for a, _ in intervals)
        ends = sorted(b for _, b in intervals)
        rooms = best = 0
        e = 0
        for s in starts:
            while ends[e] <= s:
                e += 1
                rooms -= 1
            rooms += 1
            best = max(best, rooms)
        return best""",
 },
 "wrong": {
   "note": "Opens a new room whenever a meeting overlaps the previous one (by start time) "
           "and never reuses a room that has freed up since.",
   "java": """import java.util.*;

class Solution {
    public int minMeetingRooms(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        int rooms = 1;
        for (int i = 1; i < s.length; i++)
            if (s[i][0] < s[i - 1][1]) rooms++;
        return rooms;
    }
}""",
 },
}

MI_EX1 = ([[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5])
MI_EX2 = ([[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22])


def mi_case(n, q, hi, maxlen):
    ivs = []
    for _ in range(n):
        a = rng.randint(1, hi)
        ivs.append([a, min(hi, a + rng.randint(0, maxlen))])
    return ivs, [rng.randint(1, hi) for _ in range(q)]


M_QUERY = {
 "id": "minimum-interval-to-include-each-query",
 "limits": {"intervals.length": [1, 100000], "queries.length": [1, 100000],
            "intervals[i]": [1, 10000000], "queries[i]": [1, 10000000]},
 "story": {
   "title": "The Narrowest Window",
   "brief": "<p>The message is ready, cut into pieces that must go out at fixed times. A "
            "piece is amplified best by the <em>narrowest</em> window that contains its "
            "time — a short window focuses the star's band. A window <code>[left, "
            "right]</code> contains time <code>q</code> if <code>left &lt;= q &lt;= "
            "right</code>, and its width is <code>right - left + 1</code>.</p>"
            "<p>For every transmission time, find the width of the narrowest window "
            "containing it, or <code>-1</code> if no window does.</p>",
   "directive": "For each query, return the size of the smallest interval containing it, or -1.",
   "reward": "Every piece has a window, and most have a narrow one. The message goes out in "
             "pieces over eleven nights, each focused as tightly as the star allows."
 },
 "spec": {
   "statement": "<p>You are given a 2D integer array <code>intervals</code>, where "
                "<code>intervals[i] = [left<sub>i</sub>, right<sub>i</sub>]</code> describes "
                "the <code>i<sup>th</sup></code> interval starting at "
                "<code>left<sub>i</sub></code> and ending at <code>right<sub>i</sub></code> "
                "<strong>(inclusive)</strong>. The <strong>size</strong> of an interval is "
                "defined as the number of integers it contains, or more formally "
                "<code>right<sub>i</sub> - left<sub>i</sub> + 1</code>.</p>"
                "<p>You are also given an integer array <code>queries</code>. The answer to "
                "the <code>j<sup>th</sup></code> query is the <strong>size of the smallest "
                "interval</strong> <code>i</code> such that <code>left<sub>i</sub> &lt;= "
                "queries[j] &lt;= right<sub>i</sub></code>. If no such interval exists, the "
                "answer is <code>-1</code>.</p>"
                "<p>Return <em>an array containing the answers to the queries</em>.</p>",
   "examples": [
     {"input": "intervals = [[1,4],[2,4],[3,6],[4,4]], queries = [2,3,4,5]", "output": "[3,3,1,4]",
      "explain": "Query 2: [2,4] is the smallest interval containing 2 (size 3). Query 3: [2,4] "
                 "again (3). Query 4: [4,4] (1). Query 5: [3,6] (4)."},
     {"input": "intervals = [[2,3],[2,5],[1,8],[20,25]], queries = [2,19,5,22]", "output": "[2,-1,4,6]",
      "explain": "Query 19: no interval contains it, so the answer is -1."},
   ],
   "constraints": ["1 <= intervals.length <= 10^5", "1 <= queries.length <= 10^5",
                   "intervals[i].length == 2", "1 <= left_i <= right_i <= 10^7",
                   "1 <= queries[j] <= 10^7"],
 },
 "starters": {
   "java": "class Solution {\n    public int[] minInterval(int[][] intervals, int[] queries) {\n        \n    }\n}",
   "python": "class Solution:\n    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "minInterval", "args": ["intervals", "queries"],
           "arg_types": {"intervals": "int[][]", "queries": "int[]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 60}, "time_limit_ms": {"java": 1000, "python": 10000}},
 "tests": [t({"intervals": iv, "queries": q}, min_interval(iv, q), vis) for (iv, q), vis in [
     (MI_EX1, True), (MI_EX2, True), (([[1, 1]], [1, 2]), False), (([[5, 10]], [4, 5, 10, 11]), False),
     (([[1, 10], [3, 4], [6, 7]], [5, 3, 7, 8, 1, 10]), False),
     (([[1, 100], [40, 60], [45, 55]], [50, 41, 30, 101]), False),
     *[(mi_case(n, q, hi, ml), False) for n, q, hi, ml in ((5, 6, 30, 10), (40, 50, 500, 60), (2000, 2000, 10**5, 500))],
     (mi_case(100000, 50000, 10**7, 10**5), False), (mi_case(20000, 20000, 10**7, 300), False)]],
 "hints": [
   "Checking every interval for every query is O(n · q) — ten billion here. Offline is "
   "allowed: you may answer the queries in any order you like and put the answers back "
   "in place at the end.",
   "Sort the intervals by left and the queries by value. Sweep the queries upward: every "
   "interval whose left is <= the query has started — push it into a min-heap keyed by "
   "size. Intervals whose right is < the query have already ended.",
   "For each query in sorted order: push started intervals as (size, right); pop from the "
   "top while top.right < query (lazy deletion — an ended interval can never help a larger "
   "query); the top's size is the answer, or -1 if the heap is empty. O((n + q) log n).",
 ],
 "complexity": {"time": "O((n + q) log n)", "space": "O(n + q)"},
 "viz": "intervals", "viz_input": {"mode": "query", "intervals": MI_EX1[0] + [[6, 9]], "queries": [2, 3, 4, 5, 8]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[] minInterval(int[][] intervals, int[] queries) {
        int[][] iv = intervals.clone();
        Arrays.sort(iv, (x, y) -> Integer.compare(x[0], y[0]));
        Integer[] order = new Integer[queries.length];
        for (int j = 0; j < order.length; j++) order[j] = j;
        Arrays.sort(order, (x, y) -> Integer.compare(queries[x], queries[y]));
        PriorityQueue<int[]> heap = new PriorityQueue<>((x, y) -> Integer.compare(x[0], y[0]));
        int[] out = new int[queries.length];
        int i = 0;
        for (int j : order) {
            int q = queries[j];
            while (i < iv.length && iv[i][0] <= q) {
                heap.add(new int[]{iv[i][1] - iv[i][0] + 1, iv[i][1]});
                i++;
            }
            while (!heap.isEmpty() && heap.peek()[1] < q) heap.poll();
            out[j] = heap.isEmpty() ? -1 : heap.peek()[0];
        }
        return out;
    }
}""",
   "python": """import heapq


class Solution:
    def minInterval(self, intervals, queries):
        intervals.sort()
        heap, out, i = [], {}, 0
        for q in sorted(set(queries)):
            while i < len(intervals) and intervals[i][0] <= q:
                a, b = intervals[i]
                heapq.heappush(heap, (b - a + 1, b))
                i += 1
            while heap and heap[0][1] < q:
                heapq.heappop(heap)
            out[q] = heap[0][0] if heap else -1
        return [out[q] for q in queries]""",
 },
 "wrong": {
   "note": "Pushes every interval that has started but never pops the ones that have "
           "ENDED, so a small window that closed long ago still answers later queries.",
   "java": """import java.util.*;

class Solution {
    public int[] minInterval(int[][] intervals, int[] queries) {
        int[][] iv = intervals.clone();
        Arrays.sort(iv, (x, y) -> Integer.compare(x[0], y[0]));
        Integer[] order = new Integer[queries.length];
        for (int j = 0; j < order.length; j++) order[j] = j;
        Arrays.sort(order, (x, y) -> Integer.compare(queries[x], queries[y]));
        PriorityQueue<int[]> heap = new PriorityQueue<>((x, y) -> Integer.compare(x[0], y[0]));
        int[] out = new int[queries.length];
        int i = 0;
        for (int j : order) {
            int q = queries[j];
            while (i < iv.length && iv[i][0] <= q) {
                heap.add(new int[]{iv[i][1] - iv[i][0] + 1, iv[i][1]});
                i++;
            }
            out[j] = heap.isEmpty() ? -1 : heap.peek()[0];
        }
        return out;
    }
}""",
 },
 "slow": {
   "note": "Correct, but scans every interval for every query: O(n · q).",
   "java": """class Solution {
    public int[] minInterval(int[][] intervals, int[] queries) {
        int[] out = new int[queries.length];
        for (int j = 0; j < queries.length; j++) {
            int best = -1;
            for (int[] iv : intervals)
                if (iv[0] <= queries[j] && queries[j] <= iv[1]) {
                    int size = iv[1] - iv[0] + 1;
                    if (best == -1 || size < best) best = size;
                }
            out[j] = best;
        }
        return out;
    }
}""",
 },
}


MISSIONS = [M_INSERT, M_MERGE, M_ERASE, M_ROOMS, M_ROOMS2, M_QUERY]

CINEMATIC = {
 "codename": "BROADCAST ERA",
 "title": "End of Chapter Sixteen",
 "text": "The message goes out over eleven nights.\n\n"
         "It is not a greeting, and it is not a plea. It is a description: of a species that "
         "learned to count, built ships, read an alien chart, and chose — when hiding had "
         "failed — to speak. Every piece rides the narrowest window the star offers, and the "
         "star throws it outward far louder than any dish on a moon could manage alone.\n\n"
         "On the twelfth night, the far-moon telescopes record something new at the edge of "
         "the painted Sun: a boundary, perfectly straight, where the fold stops.\n\n"
         "It is moving again. Slowly — slower than before — but towards the moons.\n\n"
         "To know how long they have, the astronomers have to understand the shape of it: a "
         "flat world with its own geometry, one that can be rotated, spiralled through and "
         "measured. Somewhere in that geometry is the point where it stops being space at all."
}

if __name__ == "__main__":
    apply(16, MISSIONS, cinematic=CINEMATIC)
