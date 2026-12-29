#!/usr/bin/env python3
"""Chapter 5 — CHAOTIC ERA, all 7 missions.

Every large expectation is computed by a helper, and each helper is first
cross-checked against an independent brute force on random small inputs.

Four of these problems (binary search, 2D matrix, both rotated-array searches)
cannot separate O(log n) from O(n) by timing at their LeetCode sizes — a linear
scan of 10^4 elements takes microseconds — so they carry no time limit. Koko and
the time-based store can be separated, and carry slow fixtures that prove it.
"""
import bisect
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(5)


# ----------------------------------------------------- expectation helpers

def bsearch(nums, target):
    i = bisect.bisect_left(nums, target)
    return i if i < len(nums) and nums[i] == target else -1


def matrix_has(matrix, target):
    return any(target in row for row in matrix)


def koko_ok(piles, h, k):
    return sum((p + k - 1) // k for p in piles) <= h


def koko(piles, h):
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if koko_ok(piles, h, mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def koko_brute(piles, h):
    k = 1
    while not koko_ok(piles, h, k):
        k += 1
    return k


def rotated(n, shift, start=0, step=1):
    base = list(range(start, start + n * step, step))
    shift %= n
    return base[shift:] + base[:shift]


def rot_index(nums, target):
    return nums.index(target) if target in nums else -1


def timemap_sim(ops, args):
    store, out = {}, []
    for op, a in zip(ops, args):
        if op == "TimeMap":
            out.append(None)
        elif op == "set":
            store.setdefault(a[0], ([], []))
            store[a[0]][0].append(a[2])
            store[a[0]][1].append(a[1])
            out.append(None)
        else:
            ts, vals = store.get(a[0], ([], []))
            i = bisect.bisect_right(ts, a[1]) - 1
            out.append(vals[i] if i >= 0 else "")
    return out


def timemap_case(n_sets, n_gets, keys, query_span_extra=5):
    """Strictly increasing timestamps across all sets, as LeetCode guarantees."""
    ops, args, t = ["TimeMap"], [[]], 0
    plan = ["set"] * n_sets + ["get"] * n_gets
    rng.shuffle(plan)
    # force at least one set before the first get
    if plan and plan[0] == "get":
        i = plan.index("set")
        plan[0], plan[i] = plan[i], plan[0]
    for kind in plan:
        if kind == "set":
            t += rng.randint(1, 4)
            ops.append("set")
            args.append([rng.choice(keys), f"v{t}", t])
        else:
            ops.append("get")
            args.append([rng.choice(keys), rng.randint(0, t + query_span_extra)])
    return {"ops": ops, "args": args, "out": timemap_sim(ops, args)}


def timemap_bulk(n_sets, n_gets, keys):
    """All sets first, then gets spread uniformly over the whole timeline — a
    linear scan from either end then averages half the history per query."""
    ops, args, t = ["TimeMap"], [[]], 0
    for _ in range(n_sets):
        t += rng.randint(1, 3)
        ops.append("set")
        args.append([rng.choice(keys), f"v{t}", t])
    for _ in range(n_gets):
        ops.append("get")
        args.append([rng.choice(keys), rng.randint(0, t)])
    return {"ops": ops, "args": args, "out": timemap_sim(ops, args)}


def median(a, b):
    m = sorted(a + b)
    n = len(m)
    return float(m[n // 2]) if n % 2 else (m[n // 2 - 1] + m[n // 2]) / 2


# Cross-check fast helpers against brute force before trusting them.
for _ in range(300):
    piles = [rng.randint(1, 30) for _ in range(rng.randint(1, 6))]
    h = rng.randint(len(piles), len(piles) + 40)
    assert koko(piles, h) == koko_brute(piles, h), (piles, h)
    nums = sorted(rng.sample(range(-50, 50), rng.randint(1, 12)))
    tgt = rng.randint(-55, 55)
    assert bsearch(nums, tgt) == (nums.index(tgt) if tgt in nums else -1)
    a = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 6)))
    b = sorted(rng.randint(-9, 9) for _ in range(rng.randint(0 if a else 1, 6)))
    m = a + b
    m.sort()
    assert median(a, b) == (m[len(m) // 2] if len(m) % 2 else (m[len(m) // 2 - 1] + m[len(m) // 2]) / 2)

# ------------------------------------------------------------ stress inputs

BIG_SORTED = list(range(-5000, 5000))
MATRIX_BIG = [[(r * 100 + c) * 2 - 10000 for c in range(100)] for r in range(100)]  # -10000..9998, evens only
KOKO_BIG = [rng.randint(1, 10 ** 9) for _ in range(10000)]
KOKO_BIG_H = 3 * 10 ** 8
KOKO_FLAT = [10 ** 9] * 10000
ROT_BIG = rotated(5000, 3217, start=-2500, step=1)
ROT_BIG_2 = rotated(5000, 1, start=-5000, step=2)
MED_A = sorted(rng.randint(-10 ** 6, 10 ** 6) for _ in range(1000))
MED_B = sorted(rng.randint(-10 ** 6, 10 ** 6) for _ in range(1000))


MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "binary-search",
 "limits": {"nums.length": [1, 10000], "nums[i]": [-9999, 9999], "target": [-9999, 9999]},
 "story": {
   "title": "The Catalogue",
   "brief": "<p>The eleven Red Coast messages were never only words. Folded inside them, "
            "compressed past anything the cryptographers noticed, is an astronomical "
            "catalogue: four centuries of Trisolaran observations, sorted by time.</p>"
            "<p>Orbital analytics wants one thing from it — a specific observation, by "
            "timestamp. The catalogue is sorted and every timestamp is unique. Reading it "
            "front to back would work. It would also be the last time anyone here trusted "
            "you with anything large.</p>",
   "directive": "Find the target's index in the sorted array, or -1. O(log n).",
   "reward": "Found — and the catalogue is already in base ten, already on a Gregorian "
             "calendar. Someone translated four hundred years of alien astronomy into "
             "human conventions before it reached you, and did not put their name on it."
 },
 "spec": {
   "statement": "<p>Given an array of integers <code>nums</code> sorted in ascending order "
                "with no duplicates, and an integer <code>target</code>, return the index "
                "of <code>target</code> in <code>nums</code>, or <code>-1</code> if it is "
                "not present.</p>"
                "<p>Your algorithm must run in <strong>O(log n)</strong> time.</p>",
   "examples": [
     {"input": "nums = [-1,0,3,5,9,12], target = 9", "output": "4", "explain": None},
     {"input": "nums = [-1,0,3,5,9,12], target = 2", "output": "-1", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 10^4", "-10^4 < nums[i], target < 10^4",
                   "all values in nums are unique", "nums is sorted ascending"],
 },
 "starters": {
   "java": "class Solution {\n    public int search(int[] nums, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def search(self, nums: list[int], target: int) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "search",
   "args": ["nums", "target"], "arg_types": {"nums": "int[]", "target": "int"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"nums": n, "target": t}, "out": bsearch(n, t), **({"visible": True} if vis else {})}
   for n, t, vis in [
       ([-1, 0, 3, 5, 9, 12], 9, True),
       ([-1, 0, 3, 5, 9, 12], 2, True),
       ([5], 5, False),
       ([5], -5, False),
       ([1, 3], 3, False),
       ([1, 3], 1, False),
       ([-9999, 0, 9999], -9999, False),
       (BIG_SORTED, 4999, False),
       (BIG_SORTED, -5000, False),
       (BIG_SORTED, 5000, False),
   ]
 ],
 "hints": [
   "The array is sorted. One comparison against the middle element tells you which half "
   "the target cannot be in.",
   "Keep two bounds, lo and hi, that always bracket where the target could still be. "
   "Compare the middle element, then discard the half that cannot contain it.",
   "Use while (lo <= hi) with mid = lo + (hi - lo) / 2; move lo = mid + 1 or hi = mid - 1. "
   "The '<=' matters: with '<' a one-element range is never examined, so a target sitting "
   "alone at the end is missed. lo + (hi - lo) / 2 avoids overflow in languages with fixed "
   "integers.",
 ],
 "complexity": {"time": "O(log n)", "space": "O(1)"},
 "viz": "binary-search",
 "viz_input": {"nums": [-1, 0, 3, 5, 9, 12, 15, 21, 30], "target": 21},
 "reference": {
   "java": """class Solution {
    public int search(int[] nums, int target) {
        int lo = 0, hi = nums.length - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return -1;
    }
}""",
   "python": """class Solution:
    def search(self, nums, target):
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1""",
 },
 "wrong": {
   "note": "Loops while lo < hi, so a one-element range is never examined: [5] with "
           "target 5 returns -1.",
   "java": """class Solution {
    public int search(int[] nums, int target) {
        int lo = 0, hi = nums.length - 1;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return -1;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "search-a-2d-matrix",
 "limits": {"matrix.length": [1, 100], "matrix[i]": [-10000, 10000], "target": [-10000, 10000]},
 "story": {
   "title": "The Star Plates",
   "brief": "<p>The catalogue's brightness readings are stored the old way — as plates. "
            "Each plate is a row of readings in rising order, and every plate begins above "
            "where the previous plate ended. Read end to end, the whole stack is one sorted "
            "list.</p>"
            "<p>Analytics needs to know whether one particular magnitude was ever recorded. "
            "If it was, the third sun crossed a threshold nobody believed it could.</p>"
            "<p>Treat the stack as what it really is.</p>",
   "directive": "Does the sorted matrix contain the target? O(log(m*n)).",
   "reward": "It was recorded — once, two hundred and ninety years before the lifeboat "
             "left. The third sun flared to a brightness that should have boiled every ocean "
             "on Trisolaris. The next plate shows the oceans still there."
 },
 "spec": {
   "statement": "<p>You are given an <code>m x n</code> integer matrix "
                "<code>matrix</code> where each row is sorted in non-decreasing order and "
                "the first integer of each row is greater than the last integer of the "
                "previous row.</p>"
                "<p>Given an integer <code>target</code>, return <code>true</code> if it is "
                "in <code>matrix</code>, or <code>false</code> otherwise. You must write a "
                "solution in <strong>O(log(m * n))</strong> time.</p>",
   "examples": [
     {"input": "matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]], target = 3",
      "output": "true", "explain": None},
     {"input": "matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]], target = 13",
      "output": "false", "explain": None},
   ],
   "constraints": ["1 <= m, n <= 100", "-10^4 <= matrix[i][j], target <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean searchMatrix(int[][] matrix, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "searchMatrix",
   "args": ["matrix", "target"], "arg_types": {"matrix": "int[][]", "target": "int"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"matrix": mx, "target": t}, "out": matrix_has(mx, t),
    **({"visible": True} if vis else {})}
   for mx, t, vis in [
       ([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3, True),
       ([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13, True),
       ([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 60, False),
       ([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 23, False),
       ([[1]], 1, False),
       ([[1]], 2, False),
       ([[1], [3], [5]], 3, False),
       ([[1, 3, 5]], 4, False),
       ([[1, 3, 5, 7], [10, 11, 16, 20]], -5, False),
       (MATRIX_BIG, 9998, False),
       (MATRIX_BIG, -10000, False),
       (MATRIX_BIG, 7777, False),
       (MATRIX_BIG, 4242, False),
   ]
 ],
 "hints": [
   "Because every row starts above the previous row's end, reading the rows left to "
   "right, top to bottom gives one sorted list of m * n numbers.",
   "You do not need to build that list. Binary search over the virtual indices 0 .. "
   "m*n - 1 and translate each index into a row and a column.",
   "For virtual index i, the cell is matrix[i / n][i % n] — divide by the number of "
   "COLUMNS, not rows. Using the row count only works on square matrices, which is exactly "
   "why it survives the first example you try.",
 ],
 "complexity": {"time": "O(log(m * n))", "space": "O(1)"},
 "viz": "binary-search", "viz_input": {"mode": "matrix", "matrix": [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], "target": 16},
 "reference": {
   "java": """class Solution {
    public boolean searchMatrix(int[][] matrix, int target) {
        int m = matrix.length, n = matrix[0].length;
        int lo = 0, hi = m * n - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            int v = matrix[mid / n][mid % n];
            if (v == target) return true;
            if (v < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return false;
    }
}""",
   "python": """class Solution:
    def searchMatrix(self, matrix, target):
        m, n = len(matrix), len(matrix[0])
        lo, hi = 0, m * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            v = matrix[mid // n][mid % n]
            if v == target:
                return True
            if v < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False""",
 },
 "wrong": {
   "note": "Maps a virtual index with the row count instead of the column count, which "
           "is only correct for square matrices.",
   "java": """class Solution {
    public boolean searchMatrix(int[][] matrix, int target) {
        int m = matrix.length, n = matrix[0].length;
        int lo = 0, hi = m * n - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            int r = Math.min(mid / m, m - 1), c = Math.min(mid % m, n - 1);
            int v = matrix[r][c];
            if (v == target) return true;
            if (v < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return false;
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "koko-eating-bananas",
 "limits": {"piles.length": [1, 10000], "piles[i]": [1, 10 ** 9], "h": [1, 10 ** 9]},
 "story": {
   "title": "Decryption Rate",
   "brief": "<p>The catalogue's deeper layers are encrypted, split into piles of blocks of "
            "wildly different sizes. The decryption farm works one pile at a time: each "
            "hour it chews through up to <em>k</em> blocks of a single pile, and if a pile "
            "has fewer left than that, the rest of the hour is wasted.</p>"
            "<p>The faster the farm runs, the brighter its power signature — and a sophon "
            "watching the grid will notice anything bright. You have <em>h</em> hours before "
            "the maintenance window closes.</p>"
            "<p>Find the slowest rate that still finishes in time.</p>",
   "directive": "Minimum integer k such that sum(ceil(pile / k)) <= h.",
   "reward": "The farm finishes with eleven minutes to spare and draws less power than the "
             "canteen. Nothing noticed. The deepest layer decrypts to a single date — four "
             "hundred and three years ago — flagged in the Trisolaran record with a symbol "
             "the cryptographers have only ever seen once before: in the word 'no'."
 },
 "spec": {
   "statement": "<p>There are <code>n</code> piles of bananas; pile <code>i</code> holds "
                "<code>piles[i]</code> bananas. Koko has <code>h</code> hours to eat them "
                "all.</p>"
                "<p>She chooses an eating speed of <code>k</code> bananas per hour. Each "
                "hour she picks one pile and eats <code>k</code> bananas from it; if the "
                "pile has fewer than <code>k</code>, she eats all of them and does not eat "
                "any more during that hour.</p>"
                "<p>Return the <strong>minimum</strong> integer <code>k</code> that lets her "
                "finish every pile within <code>h</code> hours.</p>",
   "examples": [
     {"input": "piles = [3,6,7,11], h = 8", "output": "4", "explain": None},
     {"input": "piles = [30,11,23,4,20], h = 5", "output": "30",
      "explain": "Five piles in five hours: each needs a single hour."},
     {"input": "piles = [30,11,23,4,20], h = 6", "output": "23", "explain": None},
   ],
   "constraints": ["1 <= piles.length <= 10^4", "piles.length <= h <= 10^9",
                   "1 <= piles[i] <= 10^9"],
 },
 "starters": {
   "java": "class Solution {\n    public int minEatingSpeed(int[] piles, int h) {\n        \n    }\n}",
   "python": "class Solution:\n    def minEatingSpeed(self, piles: list[int], h: int) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "minEatingSpeed",
   "args": ["piles", "h"], "arg_types": {"piles": "int[]", "h": "int"},
   "compare": "exact", "timeout": {"java": 8, "python": 10},
   "time_limit_ms": {"java": 60, "python": 1500},
 },
 "tests": [
   {"in": {"piles": p, "h": h}, "out": koko(p, h), **({"visible": True} if vis else {})}
   for p, h, vis in [
       ([3, 6, 7, 11], 8, True),
       ([30, 11, 23, 4, 20], 5, True),
       ([30, 11, 23, 4, 20], 6, True),
       ([1], 1, False),
       ([1000000000], 2, False),
       ([1000000000], 1000000000, False),
       ([312884470], 312884469, False),
       ([5, 5, 5, 5], 7, False),
       (KOKO_FLAT, 10 ** 9, False),
       (KOKO_BIG, KOKO_BIG_H, False),
       # Two hours per pile on average: the answer is in the hundreds of millions,
       # so counting k upward from 1 cannot finish.
       (KOKO_BIG, 20000, False),
   ]
 ],
 "hints": [
   "If speed k works, every faster speed also works. A yes/no question that flips exactly "
   "once as k grows is a binary search — over the answer, not over the input.",
   "Search k between 1 and max(piles). For a candidate k, the hours needed are the sum of "
   "ceil(pile / k). If that fits in h, try smaller; otherwise go faster.",
   "ceil(p / k) is (p + k - 1) / k in integer arithmetic — plain p / k floors, undercounts "
   "the hours, and makes a too-slow speed look fast enough. Keep the hour total in a long "
   "if your approach ever evaluates tiny speeds: at k = 1, ten thousand piles of 10^9 is "
   "10^13 hours. O(n log(max pile)).",
 ],
 "complexity": {"time": "O(n log m)", "space": "O(1)"},
 "viz": "binary-search", "viz_input": {"mode": "koko", "piles": [3, 6, 7, 11], "h": 8},
 "reference": {
   "java": """class Solution {
    public int minEatingSpeed(int[] piles, int h) {
        int lo = 1, hi = 0;
        for (int p : piles) hi = Math.max(hi, p);
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            long hours = 0;
            for (int p : piles) hours += (p + (long) mid - 1) / mid;
            if (hours <= h) hi = mid;
            else lo = mid + 1;
        }
        return lo;
    }
}""",
   "python": """class Solution:
    def minEatingSpeed(self, piles, h):
        lo, hi = 1, max(piles)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((p + mid - 1) // mid for p in piles) <= h:
                hi = mid
            else:
                lo = mid + 1
        return lo""",
 },
 "wrong": {
   "note": "Floors p / k instead of taking the ceiling, undercounting the hours: "
           "[3,6,7,11] with h = 8 returns 3 instead of 4.",
   "java": """class Solution {
    public int minEatingSpeed(int[] piles, int h) {
        int lo = 1, hi = 0;
        for (int p : piles) hi = Math.max(hi, p);
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            long hours = 0;
            for (int p : piles) hours += p / mid;
            if (hours <= h) hi = mid;
            else lo = mid + 1;
        }
        return lo;
    }
}""",
 },
 "slow": {
   "note": "Correct linear search upward from k = 1; the stress answers are in the "
           "hundreds of thousands, so it never gets there in time.",
   "java": """class Solution {
    public int minEatingSpeed(int[] piles, int h) {
        for (int k = 1; ; k++) {
            long hours = 0;
            for (int p : piles) hours += (p + (long) k - 1) / k;
            if (hours <= h) return k;
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "find-minimum-in-rotated-sorted-array",
 "limits": {"nums.length": [1, 5000], "nums[i]": [-5000, 5000]},
 "story": {
   "title": "Where the Record Begins",
   "brief": "<p>The observation log was kept on a ring buffer. It was sorted by time when "
            "it was written, but a ring overwrites its oldest entries, so the record you "
            "have starts somewhere in the middle of history, runs to the newest entry, and "
            "then wraps around to the oldest.</p>"
            "<p>Analytics wants the very first observation ever kept. It is the smallest "
            "timestamp — and it sits right after the place where the ring wrapped.</p>",
   "directive": "Return the minimum of a rotated sorted array (distinct values). O(log n).",
   "reward": "The oldest surviving observation is not of their own sky. It is a careful, "
             "repeated measurement of a small yellow star 4.2 light years away — ours — "
             "begun four centuries before any human sent a signal anywhere."
 },
 "spec": {
   "statement": "<p>An array of distinct integers sorted in ascending order has been "
                "<strong>rotated</strong> between <code>1</code> and <code>n</code> times "
                "— for example <code>[0,1,2,4,5,6,7]</code> might become "
                "<code>[4,5,6,7,0,1,2]</code>. Rotating it <code>n</code> times leaves it "
                "unchanged.</p>"
                "<p>Return the minimum element. You must write an algorithm that runs in "
                "<strong>O(log n)</strong> time.</p>",
   "examples": [
     {"input": "nums = [3,4,5,1,2]", "output": "1", "explain": None},
     {"input": "nums = [4,5,6,7,0,1,2]", "output": "0", "explain": None},
     {"input": "nums = [11,13,15,17]", "output": "11",
      "explain": "Rotated a full turn: still sorted."},
   ],
   "constraints": ["1 <= n <= 5000", "-5000 <= nums[i] <= 5000",
                   "all integers are unique", "nums is sorted and rotated 1 to n times"],
 },
 "starters": {
   "java": "class Solution {\n    public int findMin(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def findMin(self, nums: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "findMin",
   "args": ["nums"], "arg_types": {"nums": "int[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"nums": n}, "out": min(n), **({"visible": True} if vis else {})}
   for n, vis in [
       ([3, 4, 5, 1, 2], True),
       ([4, 5, 6, 7, 0, 1, 2], True),
       ([11, 13, 15, 17], True),
       ([1], False),
       ([2, 1], False),
       ([1, 2], False),
       ([5, 1, 2, 3, 4], False),
       ([2, 3, 4, 5, 1], False),
       (ROT_BIG, False),
       (ROT_BIG_2, False),
       (rotated(5000, 0, start=-5000, step=2), False),
   ]
 ],
 "hints": [
   "A rotated sorted array is two sorted runs. The minimum is the first element of the "
   "second run — the only place where a value is smaller than the one before it.",
   "Compare the middle element with the LAST element of the current range. If nums[mid] "
   "is greater, the drop is somewhere to the right of mid; otherwise mid is already in the "
   "second run, so the minimum is at mid or to its left.",
   "while (lo < hi): if nums[mid] > nums[hi] then lo = mid + 1 else hi = mid. Return "
   "nums[lo]. Comparing with nums[hi] rather than nums[lo] is what makes the unrotated case "
   "work — comparing with the left end sends you the wrong way on [11,13,15,17].",
 ],
 "complexity": {"time": "O(log n)", "space": "O(1)"},
 "viz": "binary-search",
 "viz_input": {"nums": [4, 5, 6, 7, 8, 0, 1, 2]},
 "reference": {
   "java": """class Solution {
    public int findMin(int[] nums) {
        int lo = 0, hi = nums.length - 1;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] > nums[hi]) lo = mid + 1;
            else hi = mid;
        }
        return nums[lo];
    }
}""",
   "python": """class Solution:
    def findMin(self, nums):
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]""",
 },
 "wrong": {
   "note": "Compares against the left end, which walks right on an unrotated array: "
           "[11,13,15,17] returns 17.",
   "java": """class Solution {
    public int findMin(int[] nums) {
        int lo = 0, hi = nums.length - 1;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] >= nums[lo]) lo = mid + 1;
            else hi = mid;
        }
        return nums[lo];
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "search-in-rotated-sorted-array",
 "limits": {"nums.length": [1, 5000], "nums[i]": [-10000, 10000], "target": [-10000, 10000]},
 "story": {
   "title": "The Departure Entry",
   "brief": "<p>Somewhere in the same ring buffer is the entry that matters: the moment a "
            "single vessel left Trisolaris, flagged with the symbol for 'no'.</p>"
            "<p>You have its timestamp from the decrypted layer. You need its position in "
            "the rotated log, so you can read what was recorded around it. One half of any "
            "range you look at is always properly sorted — that is enough.</p>",
   "directive": "Index of target in a rotated sorted array of distinct values, or -1.",
   "reward": "The entries around the departure are not navigation. They are a vote — "
             "thirty-one million in favour of answering the humans honestly, two in favour "
             "of silence. The two were the ones who held the transmitter. The lifeboat left "
             "the night of the count."
 },
 "spec": {
   "statement": "<p>An ascending array of distinct integers <code>nums</code> may have been "
                "rotated at an unknown pivot, so that it reads "
                "<code>[nums[k], ..., nums[n-1], nums[0], ..., nums[k-1]]</code>.</p>"
                "<p>Given the rotated array and an integer <code>target</code>, return the "
                "index of <code>target</code>, or <code>-1</code> if it is not present. "
                "Your algorithm must run in <strong>O(log n)</strong> time.</p>",
   "examples": [
     {"input": "nums = [4,5,6,7,0,1,2], target = 0", "output": "4", "explain": None},
     {"input": "nums = [4,5,6,7,0,1,2], target = 3", "output": "-1", "explain": None},
     {"input": "nums = [1], target = 0", "output": "-1", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 5000", "-10^4 <= nums[i], target <= 10^4",
                   "all values are unique", "nums is an ascending array, possibly rotated"],
 },
 "starters": {
   "java": "class Solution {\n    public int search(int[] nums, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def search(self, nums: list[int], target: int) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "search",
   "args": ["nums", "target"], "arg_types": {"nums": "int[]", "target": "int"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"nums": n, "target": t}, "out": rot_index(n, t), **({"visible": True} if vis else {})}
   for n, t, vis in [
       ([4, 5, 6, 7, 0, 1, 2], 0, True),
       ([4, 5, 6, 7, 0, 1, 2], 3, True),
       ([1], 0, True),
       ([1], 1, False),
       ([3, 1], 1, False),
       ([3, 1], 3, False),
       ([5, 1, 3], 5, False),
       ([5, 1, 3], 3, False),
       ([1, 3, 5], 5, False),
       ([4, 5, 6, 7, 8, 1, 2, 3], 8, False),
       (ROT_BIG, 2499, False),
       (ROT_BIG, -2500, False),
       (ROT_BIG, 9999, False),
   ]
 ],
 "hints": [
   "Cut any range at its midpoint and at least one of the two halves is in perfect sorted "
   "order — the rotation point can only be in one of them.",
   "Decide which half is sorted by comparing nums[lo] with nums[mid]. If the target lies "
   "within that sorted half's bounds, search there; otherwise it must be in the other half.",
   "If nums[lo] <= nums[mid], the left half is sorted: go left when nums[lo] <= target < "
   "nums[mid], else go right. Otherwise the right half is sorted: go right when nums[mid] < "
   "target <= nums[hi]. The '<=' in nums[lo] <= nums[mid] matters when lo == mid, which "
   "happens on every two-element range.",
 ],
 "complexity": {"time": "O(log n)", "space": "O(1)"},
 "viz": "binary-search", "viz_input": {"mode": "rotated", "nums": [4, 5, 6, 7, 0, 1, 2], "target": 0},
 "reference": {
   "java": """class Solution {
    public int search(int[] nums, int target) {
        int lo = 0, hi = nums.length - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] == target) return mid;
            if (nums[lo] <= nums[mid]) {
                if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
                else lo = mid + 1;
            } else {
                if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
                else hi = mid - 1;
            }
        }
        return -1;
    }
}""",
   "python": """class Solution:
    def search(self, nums, target):
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1""",
 },
 "wrong": {
   "note": "Uses a strict nums[lo] < nums[mid] to detect a sorted left half, which "
           "misclassifies every two-element range: [3,1] with target 1 returns -1.",
   "java": """class Solution {
    public int search(int[] nums, int target) {
        int lo = 0, hi = nums.length - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            if (nums[mid] == target) return mid;
            if (nums[lo] < nums[mid]) {
                if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
                else lo = mid + 1;
            } else {
                if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
                else hi = mid - 1;
            }
        }
        return -1;
    }
}""",
 },
},

# ------------------------------------------------------------------ 6
{
 "id": "time-based-key-value-store",
 "story": {
   "title": "Sun States",
   "brief": "<p>To read the record properly you need the state of each sun at any moment "
            "— but the catalogue only logs a sun's state when it <em>changes</em>. Between "
            "changes, the last logged state holds.</p>"
            "<p>Build a store: record a state for a sun at a timestamp, and answer \"what "
            "was this sun's state at time t\" with the most recent entry at or before t. "
            "Timestamps only ever increase as the log is written.</p>"
            "<p>There are two hundred thousand queries waiting. Scanning a sun's history for "
            "each one will still be scanning when the fleet arrives.</p>",
   "directive": "set(key, value, t) and get(key, t) -> latest value at or before t, else \"\".",
   "reward": "At the moment of the vote — and the departure — all three suns read STABLE. "
             "The lifeboat did not flee a Chaotic Era. There was no catastrophe to flee. "
             "They fled a decision."
 },
 "spec": {
   "statement": "<p>Design a time-based key-value store that can hold multiple values for "
                "the same key at different timestamps, and retrieve a key's value at a given "
                "timestamp.</p>"
                "<p>Implement <code>TimeMap</code>:</p>"
                "<ul>"
                "<li><code>TimeMap()</code> initialises the store.</li>"
                "<li><code>void set(String key, String value, int timestamp)</code> stores "
                "<code>value</code> for <code>key</code> at <code>timestamp</code>.</li>"
                "<li><code>String get(String key, int timestamp)</code> returns the value "
                "set for <code>key</code> at the largest timestamp "
                "<code>&lt;= timestamp</code>, or <code>\"\"</code> if there is none.</li>"
                "</ul>"
                "<p>All timestamps passed to <code>set</code> are <strong>strictly "
                "increasing</strong>.</p>",
   "examples": [
     {"input": '["TimeMap","set","get","get","set","get","get"]\n'
               '[[],["foo","bar",1],["foo",1],["foo",3],["foo","bar2",4],["foo",4],["foo",5]]',
      "output": '[null,null,"bar","bar",null,"bar2","bar2"]',
      "explain": "get(foo, 3) has no entry at 3, so it falls back to the one at 1."},
   ],
   "constraints": ["1 <= key.length, value.length <= 100",
                   "1 <= timestamp <= 10^7, set timestamps strictly increasing",
                   "At most 2 * 10^5 calls to set and get"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass TimeMap {\n\n    public TimeMap() {\n        \n    }\n\n    public void set(String key, String value, int timestamp) {\n        \n    }\n\n    public String get(String key, int timestamp) {\n        \n    }\n}",
   "python": "class TimeMap:\n\n    def __init__(self):\n        pass\n\n    def set(self, key: str, value: str, timestamp: int) -> None:\n        pass\n\n    def get(self, key: str, timestamp: int) -> str:\n        pass",
 },
 "judge": {
   "kind": "design", "design_class": "TimeMap", "void_ops": ["set"],
   "compare": "exact", "timeout": {"java": 12, "python": 12},
   "time_limit_ms": {"java": 250, "python": 3000},
 },
 "tests": [
   {"ops": ["TimeMap", "set", "get", "get", "set", "get", "get"],
    "args": [[], ["foo", "bar", 1], ["foo", 1], ["foo", 3], ["foo", "bar2", 4], ["foo", 4],
             ["foo", 5]],
    "out": [None, None, "bar", "bar", None, "bar2", "bar2"], "visible": True},
   {"ops": ["TimeMap", "get", "set", "get", "get"],
    "args": [[], ["x", 5], ["x", "one", 10], ["x", 9], ["y", 10]],
    "out": [None, "", None, "", ""]},
   {"ops": ["TimeMap", "set", "set", "set", "get", "get", "get"],
    "args": [[], ["a", "p", 1], ["b", "q", 2], ["a", "r", 3], ["a", 2], ["b", 3], ["a", 3]],
    "out": [None, None, None, None, "p", "q", "r"]},
   timemap_case(60, 60, ["sun-1", "sun-2", "sun-3"]),
   timemap_case(150, 150, ["k"]),
   # Stress: 50k states logged, then 50k queries spread over the whole history.
   timemap_bulk(50000, 50000, ["sun-1", "sun-2"]),
 ],
 "hints": [
   "Each key's timestamps arrive in strictly increasing order, so each key's history is "
   "already sorted — for free.",
   "Store, per key, a list of (timestamp, value) pairs appended in order. A get is then "
   "'the last pair with timestamp <= t' in a sorted list — binary search.",
   "Map<String, List<...>> plus a binary search for the rightmost timestamp <= t is "
   "O(log n) per get. A TreeMap per key with floorEntry(t) does the same job directly. "
   "Scanning the history linearly is O(n) per get — 50k queries over 50k entries is the "
   "case that makes the difference.",
 ],
 "complexity": {"time": "O(log n)", "space": "O(n)"},
 "viz": "binary-search", "viz_input": {"mode": "timemap", "ops": ["TimeMap", "set", "get", "get", "set", "get", "get", "get"], "args": [[], ["foo", "bar", 1], ["foo", 1], ["foo", 3], ["foo", "bar2", 4], ["foo", 4], ["foo", 5], ["foo", 0]]},
 "reference": {
   "java": """import java.util.*;

class TimeMap {
    private final Map<String, TreeMap<Integer, String>> store = new HashMap<>();

    public TimeMap() {}

    public void set(String key, String value, int timestamp) {
        store.computeIfAbsent(key, k -> new TreeMap<>()).put(timestamp, value);
    }

    public String get(String key, int timestamp) {
        TreeMap<Integer, String> history = store.get(key);
        if (history == null) return "";
        Map.Entry<Integer, String> e = history.floorEntry(timestamp);
        return e == null ? "" : e.getValue();
    }
}""",
   "python": """import bisect


class TimeMap:

    def __init__(self):
        self.times = {}
        self.values = {}

    def set(self, key, value, timestamp):
        self.times.setdefault(key, []).append(timestamp)
        self.values.setdefault(key, []).append(value)

    def get(self, key, timestamp):
        ts = self.times.get(key)
        if not ts:
            return ""
        i = bisect.bisect_right(ts, timestamp) - 1
        return self.values[key][i] if i >= 0 else \"\"""",
 },
 "wrong": {
   "note": "Returns the latest value for the key regardless of the query timestamp, so a "
           "query into the past gets the future.",
   "java": """import java.util.*;

class TimeMap {
    private final Map<String, String> latest = new HashMap<>();

    public TimeMap() {}

    public void set(String key, String value, int timestamp) {
        latest.put(key, value);
    }

    public String get(String key, int timestamp) {
        return latest.getOrDefault(key, "");
    }
}""",
 },
 "slow": {
   "note": "Correct, but scans the key's whole history on every get.",
   "java": """import java.util.*;

class TimeMap {
    private final Map<String, List<int[]>> times = new HashMap<>();
    private final Map<String, List<String>> values = new HashMap<>();

    public TimeMap() {}

    public void set(String key, String value, int timestamp) {
        times.computeIfAbsent(key, k -> new ArrayList<>()).add(new int[]{timestamp});
        values.computeIfAbsent(key, k -> new ArrayList<>()).add(value);
    }

    public String get(String key, int timestamp) {
        List<int[]> ts = times.get(key);
        if (ts == null) return "";
        String best = "";
        for (int i = 0; i < ts.size(); i++) {
            if (ts.get(i)[0] <= timestamp) best = values.get(key).get(i);
        }
        return best;
    }
}""",
 },
},

# ------------------------------------------------------------------ 7 (BOSS)
{
 "id": "median-of-two-sorted-arrays",
 "limits": {"nums1.length": [0, 1000], "nums2.length": [0, 1000], "nums1[i]": [-10 ** 6, 10 ** 6], "nums2[i]": [-10 ** 6, 10 ** 6]},
 "story": {
   "title": "The Midpoint",
   "brief": "<p>Two calendars, two catalogues — the human record of our own sun, and the "
            "Trisolaran record of it — each already sorted by epoch. To align them you need "
            "their combined midpoint: the median epoch across both.</p>"
            "<p>Merging them would answer it, and analytics would accept that. You will "
            "not. The interviewers you are training for will ask what happens when each "
            "catalogue is a trillion entries long, and the honest answer is that you never "
            "needed most of them.</p>",
   "directive": "Median of the two sorted arrays combined. Target O(log(min(m, n))).",
   "reward": "Aligned. The two records agree on every flare, every sunspot cycle, for four "
             "centuries — except one: the Trisolaran record shows our sun amplifying a "
             "signal in 1971 that no human instrument logged. The reply did not come from "
             "Red Coast first. Someone answered before Ye Wenjie ever did."
 },
 "spec": {
   "statement": "<p>Given two sorted arrays <code>nums1</code> and <code>nums2</code> of "
                "sizes <code>m</code> and <code>n</code>, return the "
                "<strong>median</strong> of the two arrays combined.</p>"
                "<p>The overall run time complexity should be "
                "<strong>O(log (m+n))</strong>. If the combined length is even, the median "
                "is the mean of the two middle values.</p>",
   "examples": [
     {"input": "nums1 = [1,3], nums2 = [2]", "output": "2.00000",
      "explain": "Merged: [1,2,3]; the median is 2."},
     {"input": "nums1 = [1,2], nums2 = [3,4]", "output": "2.50000",
      "explain": "Merged: [1,2,3,4]; the median is (2 + 3) / 2."},
   ],
   "constraints": ["0 <= m, n <= 1000", "1 <= m + n <= 2000",
                   "-10^6 <= nums1[i], nums2[i] <= 10^6"],
 },
 "starters": {
   "java": "class Solution {\n    public double findMedianSortedArrays(int[] nums1, int[] nums2) {\n        \n    }\n}",
   "python": "class Solution:\n    def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "findMedianSortedArrays",
   "args": ["nums1", "nums2"], "arg_types": {"nums1": "int[]", "nums2": "int[]"},
   "compare": "float_tol", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"nums1": a, "nums2": b}, "out": median(a, b), **({"visible": True} if vis else {})}
   for a, b, vis in [
       ([1, 3], [2], True),
       ([1, 2], [3, 4], True),
       ([], [1], False),
       ([2], [], False),
       ([0, 0], [0, 0], False),
       ([1, 2, 3, 4, 5], [6, 7, 8, 9, 10], False),
       ([-1000000, 1000000], [0], False),
       ([1, 3, 5, 7], [2, 4, 6], False),
       ([100], [1, 2, 3, 4, 5, 6, 7, 8], False),
       ([1, 1, 1], [1, 1, 1, 2], False),
       (MED_A, MED_B, False),
       (MED_A[:999], MED_B, False),
   ]
 ],
 "hints": [
   "The median splits the combined data into a left half and a right half of equal size. "
   "You do not need to merge to find that split — you need to know how many elements each "
   "array contributes to the left half.",
   "If nums1 contributes i elements, nums2 must contribute half - i. The split is right "
   "exactly when everything on the left is <= everything on the right: "
   "nums1[i-1] <= nums2[j] and nums2[j-1] <= nums1[i]. Binary search on i.",
   "Binary search i over the SHORTER array, 0..m, with j = (m + n + 1) / 2 - i. Treat "
   "out-of-range neighbours as -infinity / +infinity. When the split is valid: odd total → "
   "max of the left edges; even → (max of left edges + min of right edges) / 2.0. Merging "
   "is O(m+n), and it is what most people write first — it passes here, but expect the "
   "follow-up question.",
 ],
 "complexity": {"time": "O(log(min(m, n)))", "space": "O(1)"},
 "viz": "binary-search", "viz_input": {"mode": "median", "nums1": [1, 3, 8, 9, 15], "nums2": [7, 11, 18, 19, 21, 25]},
 "reference": {
   "java": """class Solution {
    public double findMedianSortedArrays(int[] nums1, int[] nums2) {
        if (nums1.length > nums2.length) return findMedianSortedArrays(nums2, nums1);
        int m = nums1.length, n = nums2.length, half = (m + n + 1) / 2;
        int lo = 0, hi = m;
        while (lo <= hi) {
            int i = (lo + hi) / 2, j = half - i;
            int aLeft = i == 0 ? Integer.MIN_VALUE : nums1[i - 1];
            int aRight = i == m ? Integer.MAX_VALUE : nums1[i];
            int bLeft = j == 0 ? Integer.MIN_VALUE : nums2[j - 1];
            int bRight = j == n ? Integer.MAX_VALUE : nums2[j];
            if (aLeft <= bRight && bLeft <= aRight) {
                if ((m + n) % 2 == 1) return Math.max(aLeft, bLeft);
                return (Math.max(aLeft, bLeft) + (double) Math.min(aRight, bRight)) / 2.0;
            }
            if (aLeft > bRight) hi = i - 1;
            else lo = i + 1;
        }
        throw new IllegalStateException("inputs not sorted");
    }
}""",
   "python": """class Solution:
    def findMedianSortedArrays(self, nums1, nums2):
        a, b = nums1, nums2
        if len(a) > len(b):
            a, b = b, a
        m, n = len(a), len(b)
        half = (m + n + 1) // 2
        lo, hi = 0, m
        inf = float("inf")
        while lo <= hi:
            i = (lo + hi) // 2
            j = half - i
            a_left = a[i - 1] if i > 0 else -inf
            a_right = a[i] if i < m else inf
            b_left = b[j - 1] if j > 0 else -inf
            b_right = b[j] if j < n else inf
            if a_left <= b_right and b_left <= a_right:
                if (m + n) % 2:
                    return float(max(a_left, b_left))
                return (max(a_left, b_left) + min(a_right, b_right)) / 2
            if a_left > b_right:
                hi = i - 1
            else:
                lo = i + 1""",
 },
 "wrong": {
   "note": "Returns the single middle element even when the combined length is even: "
           "[1,2] + [3,4] gives 3.0 instead of 2.5.",
   "java": """class Solution {
    public double findMedianSortedArrays(int[] nums1, int[] nums2) {
        int[] m = new int[nums1.length + nums2.length];
        int i = 0, j = 0, k = 0;
        while (i < nums1.length && j < nums2.length) m[k++] = nums1[i] <= nums2[j] ? nums1[i++] : nums2[j++];
        while (i < nums1.length) m[k++] = nums1[i++];
        while (j < nums2.length) m[k++] = nums2[j++];
        return m[m.length / 2];
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "CHAOTIC ERA",
 "title": "End of Chapter Five",
 "text": "Here is what four centuries of Trisolaran record says, once it is read in "
         "order:\n\n"
         "They found our sun long before we found them. They watched it for four hundred "
         "years, patiently, the way you watch something you have decided not to touch.\n\n"
         "When a signal finally came from Earth, thirty-one million of them voted to answer "
         "it honestly — to warn us. Two voted for silence, and those two held the "
         "transmitter. The night of the count, a single vessel left in a Stable Era, under "
         "three calm suns, carrying the people who had lost.\n\n"
         "And our sun amplified a reply in 1971 that no human instrument logged. Red Coast "
         "was not the first voice. It was the second. Someone on Earth answered first, and "
         "the record of who has been cut out of every archive you have been given — "
         "neatly, the way you would cut a name out of a chain of command.\n\n"
         "You write it up and send it to your director. The report comes back a day later, "
         "approved, with one paragraph missing. Your director says she never saw that "
         "paragraph. The person she forwarded it to says the same.\n\n"
         "Each link in the chain knows only the next one. Somewhere in it, one link is "
         "lying."
}

if __name__ == "__main__":
    apply(5, MISSIONS, cinematic=CINEMATIC)
