#!/usr/bin/env python3
"""Chapter 14 — DIMENSIONAL COLLAPSE, all 11 missions (2-D Dynamic Programming).

Every expected output comes from a table DP that is first cross-checked against
an exhaustive search on random small inputs: every path, every subsequence,
every action sequence, every sign assignment, every burst order — and, for the
regex matcher, Python's own re.fullmatch.

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import itertools
import math
import random
import re
import string
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(14)
LOWER = string.ascii_lowercase
INT_MAX = 2**31 - 1


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def unique_paths(m, n):
    return math.comb(m + n - 2, m - 1)


def unique_paths_brute(m, n):
    row = [1] * n
    for _ in range(1, m):
        for c in range(1, n):
            row[c] += row[c - 1]
    return row[-1]


def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b):
            cur.append(prev[j] + 1 if ca == cb else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def is_subseq(x, y):
    it = iter(y)
    return all(c in it for c in x)


def lcs_brute(a, b):
    for size in range(len(a), -1, -1):
        for idx in itertools.combinations(range(len(a)), size):
            if is_subseq("".join(a[i] for i in idx), b):
                return size
    return 0


def cooldown(prices):
    hold, sold, rest = -10**9, 0, 0
    for p in prices:
        hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
    return max(sold, rest)


def cooldown_brute(prices):
    best = 0

    def go(i, holding, cool, profit):
        nonlocal best
        if i == len(prices):
            best = max(best, profit)
            return
        go(i + 1, holding, False, profit)  # do nothing
        if holding:
            go(i + 1, False, True, profit + prices[i])
        elif not cool:
            go(i + 1, True, False, profit - prices[i])

    go(0, False, False, 0)
    return best


def change(amount, coins):
    dp = [1] + [0] * amount
    for c in coins:
        for a in range(c, amount + 1):
            dp[a] += dp[a - c]
    return dp[amount]


def change_brute(amount, coins):
    def go(i, left):
        if left == 0:
            return 1
        if i == len(coins):
            return 0
        return sum(go(i + 1, left - k * coins[i]) for k in range(left // coins[i] + 1))
    return go(0, amount)


def target_sum(nums, target):
    ways = {0: 1}
    for x in nums:
        nxt = {}
        for s, w in ways.items():
            nxt[s + x] = nxt.get(s + x, 0) + w
            nxt[s - x] = nxt.get(s - x, 0) + w
        ways = nxt
    return ways.get(target, 0)


def target_sum_brute(nums, target):
    return sum(1 for signs in itertools.product((1, -1), repeat=len(nums))
               if sum(s * x for s, x in zip(signs, nums)) == target)


def interleave(s1, s2, s3):
    if len(s1) + len(s2) != len(s3):
        return False
    ok = [[False] * (len(s2) + 1) for _ in range(len(s1) + 1)]
    ok[0][0] = True
    for i in range(len(s1) + 1):
        for j in range(len(s2) + 1):
            if i and ok[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
                ok[i][j] = True
            if j and ok[i][j - 1] and s2[j - 1] == s3[i + j - 1]:
                ok[i][j] = True
    return ok[len(s1)][len(s2)]


def interleave_brute(s1, s2, s3):
    if not s3:
        return not s1 and not s2
    return ((bool(s1) and s1[0] == s3[0] and interleave_brute(s1[1:], s2, s3[1:]))
            or (bool(s2) and s2[0] == s3[0] and interleave_brute(s1, s2[1:], s3[1:])))


def lip(mat):
    R, C = len(mat), len(mat[0])
    cells = sorted((mat[r][c], r, c) for r in range(R) for c in range(C))
    best = [[1] * C for _ in range(R)]
    for v, r, c in reversed(cells):  # highest first: a cell's path goes only upwards
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < R and 0 <= nc < C and mat[nr][nc] > v:
                best[r][c] = max(best[r][c], 1 + best[nr][nc])
    return max(max(row) for row in best)


def lip_brute(mat):
    R, C = len(mat), len(mat[0])

    def dfs(r, c):
        out = 1
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < R and 0 <= nc < C and mat[nr][nc] > mat[r][c]:
                out = max(out, 1 + dfs(nr, nc))
        return out

    return max(dfs(r, c) for r in range(R) for c in range(C))


def num_distinct(s, t_):
    dp = [1] + [0] * len(t_)
    for ch in s:
        for j in range(len(t_), 0, -1):
            if t_[j - 1] == ch:
                dp[j] += dp[j - 1]
    return dp[len(t_)]


def num_distinct_brute(s, t_):
    return sum(1 for idx in itertools.combinations(range(len(s)), len(t_))
               if "".join(s[i] for i in idx) == t_)


def edit(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(prev[j - 1] if ca == cb else 1 + min(prev[j - 1], prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def edit_brute(a, b):
    """BFS over strings reachable by single edits (letters drawn from both words)."""
    if a == b:
        return 0
    alpha = sorted(set(a + b)) or ["a"]
    seen, frontier, d = {a}, [a], 0
    while frontier:
        d += 1
        nxt = []
        for w in frontier:
            cand = set()
            for i in range(len(w) + 1):
                for ch in alpha:
                    cand.add(w[:i] + ch + w[i:])
            for i in range(len(w)):
                cand.add(w[:i] + w[i + 1:])
                for ch in alpha:
                    cand.add(w[:i] + ch + w[i + 1:])
            for x in sorted(cand):
                if x == b:
                    return d
                if x not in seen and len(x) <= max(len(a), len(b)) + 1:
                    seen.add(x)
                    nxt.append(x)
        frontier = nxt
    raise AssertionError


def burst(nums):
    a = [1] + nums + [1]
    n = len(a)
    dp = [[0] * n for _ in range(n)]
    for gap in range(2, n):
        for lo in range(n - gap):
            hi = lo + gap
            dp[lo][hi] = max(a[lo] * a[k] * a[hi] + dp[lo][k] + dp[k][hi] for k in range(lo + 1, hi))
    return dp[0][n - 1]


def burst_brute(nums):
    @lru_cache(maxsize=None)
    def go(rest):
        if not rest:
            return 0
        best = 0
        for i in range(len(rest)):
            left = rest[i - 1] if i else 1
            right = rest[i + 1] if i + 1 < len(rest) else 1
            best = max(best, left * rest[i] * right + go(rest[:i] + rest[i + 1:]))
        return best
    return go(tuple(nums))


def regex(s, p):
    m, n = len(s), len(p)
    ok = [[False] * (n + 1) for _ in range(m + 1)]
    ok[m][n] = True
    for i in range(m, -1, -1):
        for j in range(n - 1, -1, -1):
            first = i < m and p[j] in (s[i], ".")
            if j + 1 < n and p[j + 1] == "*":
                ok[i][j] = ok[i][j + 2] or (first and ok[i + 1][j])
            else:
                ok[i][j] = first and ok[i + 1][j + 1]
    return ok[0][0]


def regex_brute(s, p):
    return re.fullmatch(p, s) is not None


# ============================================================= generators

def rstr(n, alpha):
    return "".join(rng.choice(alpha) for _ in range(n))


def shuffle_merge(a, b):
    """A random interleaving of a and b (so the answer is true)."""
    out, i, j = [], 0, 0
    while i < len(a) or j < len(b):
        if j == len(b) or (i < len(a) and rng.random() < 0.5):
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return "".join(out)


def snake_matrix(R, C):
    """Values climb along a boustrophedon: one increasing path through every cell."""
    m = [[0] * C for _ in range(R)]
    v = 0
    for r in range(R):
        cols = range(C) if r % 2 == 0 else range(C - 1, -1, -1)
        for c in cols:
            m[r][c] = v
            v += 1
    return m


def spiral_matrix(n, start=0, step=1):
    g = [[0] * n for _ in range(n)]
    top, bot, left, right, v = 0, n - 1, 0, n - 1, start
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            g[top][c] = v
            v += step
        for r in range(top + 1, bot + 1):
            g[r][right] = v
            v += step
        if top < bot:
            for c in range(right - 1, left - 1, -1):
                g[bot][c] = v
                v += step
        if left < right:
            for r in range(bot - 1, top, -1):
                g[r][left] = v
                v += step
        top, bot, left, right = top + 1, bot - 1, left + 1, right - 1
    return g


def rand_pattern(alpha, n):
    """Random valid regex over alpha + '.', with '*' only after a letter or dot."""
    out = []
    while len(out) < n:
        out.append(rng.choice(alpha + "."))
        if len(out) < n and rng.random() < 0.4:
            out.append("*")
    return "".join(out)[:n]  # never starts with '*': a letter or dot always comes first


def pattern_for(s):
    """A pattern built from s itself (so it usually matches), with stars sprinkled in."""
    out = []
    for ch in s:
        r = rng.random()
        if r < 0.15:
            out.append(".")
        elif r < 0.3:
            out += [ch, "*"]
            if rng.random() < 0.5:
                out += [rng.choice("ab"), "*"]
        else:
            out.append(ch)
    return "".join(out)[:20]


# ============================================================ self-checks

def _selfcheck():
    for m in range(1, 9):
        for n in range(1, 9):
            assert unique_paths(m, n) == unique_paths_brute(m, n)
    for _ in range(500):
        a, b = rstr(rng.randint(1, 7), "abc"), rstr(rng.randint(1, 7), "abc")
        assert lcs(a, b) == lcs_brute(a, b)

        pr = [rng.randint(0, 9) for _ in range(rng.randint(1, 9))]
        assert cooldown(pr) == cooldown_brute(pr)

        coins = rng.sample(range(1, 12), rng.randint(1, 4))
        amt = rng.randint(0, 25)
        assert change(amt, coins) == change_brute(amt, coins)

        nums = [rng.randint(0, 6) for _ in range(rng.randint(1, 10))]
        tg = rng.randint(-sum(nums) - 2, sum(nums) + 2)
        assert target_sum(nums, tg) == target_sum_brute(nums, tg)

        s1, s2 = rstr(rng.randint(0, 5), "ab"), rstr(rng.randint(0, 5), "ab")
        s3 = shuffle_merge(s1, s2) if rng.random() < 0.5 else rstr(rng.randint(0, 10), "ab")
        assert interleave(s1, s2, s3) == interleave_brute(s1, s2, s3)

        mat = [[rng.randint(0, 9) for _ in range(rng.randint(1, 4))] for _ in range(1)]
        mat = [[rng.randint(0, 9) for _ in range(len(mat[0]))] for _ in range(rng.randint(1, 4))]
        assert lip(mat) == lip_brute(mat)

        s, tt = rstr(rng.randint(1, 9), "ab"), rstr(rng.randint(1, 4), "ab")
        assert num_distinct(s, tt) == num_distinct_brute(s, tt)

        w1, w2 = rstr(rng.randint(0, 4), "abc"), rstr(rng.randint(0, 4), "abc")
        assert edit(w1, w2) == edit_brute(w1, w2), (w1, w2)

        bl = [rng.randint(0, 9) for _ in range(rng.randint(1, 6))]
        assert burst(bl) == burst_brute(bl)

        rs = rstr(rng.randint(1, 8), "ab")
        rp = pattern_for(rs) if rng.random() < 0.5 else rand_pattern("ab", rng.randint(1, 8))
        assert regex(rs, rp) == regex_brute(rs, rp), (rs, rp)
    print("self-checks ok")


_selfcheck()


# ================================================================== missions

def naive_note(what):
    return f"Correct, but {what} with plain recursion and no memo — exponentially many " \
           f"repeats of the same subproblems."


def up_case(m, n):
    assert unique_paths(m, n) <= 2 * 10**9, (m, n)
    return (m, n)


M_PATHS = {
 "id": "unique-paths",
 "limits": {"m": [1, 100], "n": [1, 100]},
 "story": {
   "title": "Escape Corridors",
   "brief": "<p>The fold is coming in from Neptune's orbit, and the outer stations are "
            "evacuating through a lattice of transfer corridors. The lattice is a grid of "
            "<code>m</code> rows and <code>n</code> columns; the shuttles enter at the "
            "top-left junction and the jump gate is at the bottom-right.</p>"
            "<p>Shuttles may only move away from the fold — one junction right or one "
            "junction down at a time. Traffic control wants to spread the convoy over every "
            "possible route: how many distinct routes are there?</p>",
   "directive": "Return the number of unique paths from the top-left to the bottom-right corner.",
   "reward": "Seven hundred million routes through the largest lattice — more than there are "
             "shuttles. Traffic control spreads the convoy thin and nothing jams."
 },
 "spec": {
   "statement": "<p>There is a robot on an <code>m x n</code> grid. The robot is initially "
                "located at the <strong>top-left corner</strong> (i.e., "
                "<code>grid[0][0]</code>). The robot tries to move to the "
                "<strong>bottom-right corner</strong> (i.e., <code>grid[m - 1][n - 1]</code>). "
                "The robot can only move either down or right at any point in time.</p>"
                "<p>Given the two integers <code>m</code> and <code>n</code>, return <em>the "
                "number of possible unique paths that the robot can take to reach the "
                "bottom-right corner</em>.</p>"
                "<p>The test cases are generated so that the answer will be less than or "
                "equal to <code>2 * 10<sup>9</sup></code>.</p>",
   "examples": [
     {"input": "m = 3, n = 7", "output": "28", "explain": None},
     {"input": "m = 3, n = 2", "output": "3",
      "explain": "From the top-left corner there are 3 ways to reach the bottom-right corner: "
                 "Right -> Down -> Down, Down -> Down -> Right, Down -> Right -> Down."},
   ],
   "constraints": ["1 <= m, n <= 100"],
 },
 "starters": {
   "java": "class Solution {\n    public int uniquePaths(int m, int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def uniquePaths(self, m: int, n: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "uniquePaths", "args": ["m", "n"],
           "arg_types": {"m": "int", "n": "int"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 200, "python": 2000}},
 "tests": [t({"m": m, "n": n}, unique_paths(m, n), vis) for (m, n), vis in [
     (up_case(3, 7), True), (up_case(3, 2), True), (up_case(1, 1), False), (up_case(1, 100), False),
     (up_case(100, 1), False), (up_case(2, 2), False), (up_case(10, 10), False),
     (up_case(100, 3), False), (up_case(33, 7), False), (up_case(17, 17), False),
     (up_case(13, 23), False), (up_case(23, 12), False), (up_case(51, 9), False)]],
 "hints": [
   "The last move into any cell came from the cell above it or the cell to its left, "
   "and those two groups of routes are disjoint. So paths(r, c) = paths(r - 1, c) + "
   "paths(r, c - 1).",
   "Every cell in the first row or first column has exactly one route. Fill the grid "
   "row by row; recursion without a memo recomputes each cell once per route through it — "
   "hundreds of millions of times here.",
   "Keep one row: row = [1] * n; repeat m - 1 times: for c in 1..n-1: row[c] += row[c - 1]. "
   "Return row[n - 1]. O(m · n) time, O(n) space. (It is also C(m + n - 2, m - 1) — but "
   "computing that with factorials overflows long past 20!.)",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(n)"},
 "viz": "dp-2d", "viz_input": {"mode": "paths", "m": 4, "n": 6},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int uniquePaths(int m, int n) {
        int[] row = new int[n];
        Arrays.fill(row, 1);
        for (int r = 1; r < m; r++)
            for (int c = 1; c < n; c++)
                row[c] += row[c - 1];
        return row[n - 1];
    }
}""",
   "python": """class Solution:
    def uniquePaths(self, m, n):
        row = [1] * n
        for _ in range(m - 1):
            for c in range(1, n):
                row[c] += row[c - 1]
        return row[-1]""",
 },
 "wrong": {
   "note": "Uses the closed form C(m+n-2, m-1) with factorials in a long — 21! already "
           "overflows, so larger grids come out as garbage.",
   "java": """class Solution {
    public int uniquePaths(int m, int n) {
        return (int) (fact(m + n - 2) / (fact(m - 1) * fact(n - 1)));
    }

    private long fact(int k) {
        long f = 1;
        for (int i = 2; i <= k; i++) f *= i;
        return f;
    }
}""",
 },
 "slow": {
   "note": naive_note("adds the routes from above and from the left"),
   "java": """class Solution {
    public int uniquePaths(int m, int n) {
        if (m == 1 || n == 1) return 1;
        return uniquePaths(m - 1, n) + uniquePaths(m, n - 1);
    }
}""",
 },
}

LCS_BIG = (rstr(1000, "abcd"), rstr(1000, "abcd"))

M_LCS = {
 "id": "longest-common-subsequence",
 "limits": {"text1.length": [1, 1000], "text2.length": [1, 1000]},
 "story": {
   "title": "What Survives the Fold",
   "brief": "<p>The first station to be flattened kept transmitting as it went down into "
            "the plane. Its final status log arrived twice: once from a relay before the "
            "fold reached it, once from a relay after. The second copy is damaged — glyphs "
            "lost, glyphs smeared into others.</p>"
            "<p>The archivists want a measure of how much survived: the length of the "
            "longest sequence of glyphs that appears in both copies in the same order, not "
            "necessarily side by side.</p>",
   "directive": "Return the length of the longest common subsequence of text1 and text2.",
   "reward": "Most of the log survived. The part that did not is the last line — the one "
             "written while the station was already half flat."
 },
 "spec": {
   "statement": "<p>Given two strings <code>text1</code> and <code>text2</code>, return "
                "<em>the length of their longest <strong>common subsequence</strong></em>. "
                "If there is no common subsequence, return <code>0</code>.</p>"
                "<p>A <strong>subsequence</strong> of a string is a new string generated from "
                "the original string with some characters (can be none) deleted without "
                "changing the relative order of the remaining characters. For example, "
                "<code>\"ace\"</code> is a subsequence of <code>\"abcde\"</code>.</p>",
   "examples": [
     {"input": 'text1 = "abcde", text2 = "ace"', "output": "3",
      "explain": 'The longest common subsequence is "ace" and its length is 3.'},
     {"input": 'text1 = "abc", text2 = "abc"', "output": "3", "explain": None},
     {"input": 'text1 = "abc", text2 = "def"', "output": "0", "explain": None},
   ],
   "constraints": ["1 <= text1.length, text2.length <= 1000",
                   "text1 and text2 consist of only lowercase English characters."],
 },
 "starters": {
   "java": "class Solution {\n    public int longestCommonSubsequence(String text1, String text2) {\n        \n    }\n}",
   "python": "class Solution:\n    def longestCommonSubsequence(self, text1: str, text2: str) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "longestCommonSubsequence", "args": ["text1", "text2"],
           "arg_types": {"text1": "string", "text2": "string"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"text1": a, "text2": b}, lcs(a, b), vis) for (a, b), vis in [
     (("abcde", "ace"), True), (("abc", "abc"), True), (("abc", "def"), True),
     (("cab", "abc"), False), (("a", "a"), False), (("a", "b"), False),
     (("bsbininm", "jmjkbkjkv"), False), (("ezupkr", "ubmrapg"), False),
     *[((rstr(n, al), rstr(m, al)), False) for n, m, al in ((8, 9, "ab"), (30, 25, "abc"), (200, 300, LOWER))],
     (LCS_BIG, False), (("a" * 1000, "a" * 1000), False), (("ab" * 500, "ba" * 500), False),
     ((rstr(1000, "abc"), rstr(1000, "def")), False)]],
 "hints": [
   "Matching each letter of text1 to its next occurrence in text2 is greedy and can lock in "
   "a bad pairing (\"cab\" vs \"abc\"). Compare prefixes instead: L[i][j] = LCS of the first "
   "i letters of text1 and the first j of text2.",
   "If text1[i - 1] == text2[j - 1], both letters can end the subsequence: L[i][j] = "
   "L[i - 1][j - 1] + 1. Otherwise one of them is unused: L[i][j] = max(L[i - 1][j], "
   "L[i][j - 1]). Row 0 and column 0 are all 0.",
   "Fill the (n + 1) × (m + 1) table row by row; the answer is the bottom-right cell. "
   "O(n · m) time; keeping only the previous row gives O(m) space.",
 ],
 "complexity": {"time": "O(n · m)", "space": "O(m)"},
 "viz": "dp-2d", "viz_input": {"mode": "lcs", "a": "abcde", "b": "ace"},
 "reference": {
   "java": """class Solution {
    public int longestCommonSubsequence(String text1, String text2) {
        int m = text2.length();
        int[] prev = new int[m + 1], cur = new int[m + 1];
        for (int i = 1; i <= text1.length(); i++) {
            char a = text1.charAt(i - 1);
            for (int j = 1; j <= m; j++)
                cur[j] = a == text2.charAt(j - 1) ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
            int[] t = prev;
            prev = cur;
            cur = t;
        }
        return prev[m];
    }
}""",
   "python": """class Solution:
    def longestCommonSubsequence(self, text1, text2):
        prev = [0] * (len(text2) + 1)
        for a in text1:
            cur = [0]
            for j, b in enumerate(text2):
                cur.append(prev[j] + 1 if a == b else max(prev[j + 1], cur[j]))
            prev = cur
        return prev[-1]""",
 },
 "wrong": {
   "note": "Greedy two-pointer: matches each letter of text1 to its next occurrence in text2 "
           "and never reconsiders, so an early match can block a longer one.",
   "java": """class Solution {
    public int longestCommonSubsequence(String text1, String text2) {
        int j = 0, count = 0;
        for (int i = 0; i < text1.length(); i++) {
            int at = text2.indexOf(text1.charAt(i), j);
            if (at >= 0) {
                count++;
                j = at + 1;
            }
        }
        return count;
    }
}""",
 },
 "slow": {
   "note": naive_note("tries dropping a letter from either string"),
   "java": """class Solution {
    public int longestCommonSubsequence(String text1, String text2) {
        return go(text1, text2, 0, 0);
    }

    private int go(String a, String b, int i, int j) {
        if (i == a.length() || j == b.length()) return 0;
        if (a.charAt(i) == b.charAt(j)) return 1 + go(a, b, i + 1, j + 1);
        return Math.max(go(a, b, i + 1, j), go(a, b, i, j + 1));
    }
}""",
 },
}

M_COOLDOWN = {
 "id": "best-time-to-buy-and-sell-stock-with-cooldown",
 "limits": {"prices.length": [1, 5000], "prices[i]": [0, 1000]},
 "story": {
   "title": "The Fuel Market",
   "brief": "<p>With the outer system collapsing, fuel is the only currency that matters, "
            "and its price swings wildly day to day. A courier can hold at most one tank at "
            "a time: buy it, later sell it, repeat as often as they like.</p>"
            "<p>There is a catch. After selling, the courier spends the next day hauling the "
            "empty tank back — no buying that day. Given each day's price, what is the most "
            "fuel-credit the courier can end up with?</p>",
   "directive": "Return the maximum profit with a one-day cooldown after each sale.",
   "reward": "The courier's best schedule skips some profitable trades entirely — a small "
             "gain today that would cost the cooldown before a bigger one tomorrow."
 },
 "spec": {
   "statement": "<p>You are given an array <code>prices</code> where <code>prices[i]</code> "
                "is the price of a given stock on the <code>i<sup>th</sup></code> day.</p>"
                "<p>Find the maximum profit you can achieve. You may complete as many "
                "transactions as you like (i.e., buy one and sell one share of the stock "
                "multiple times) with the following restrictions:</p>"
                "<ul><li>After you sell your stock, you cannot buy stock on the next day "
                "(i.e., cooldown one day).</li></ul>"
                "<p><strong>Note:</strong> You may not engage in multiple transactions "
                "simultaneously (i.e., you must sell the stock before you buy again).</p>",
   "examples": [
     {"input": "prices = [1,2,3,0,2]", "output": "3",
      "explain": "transactions = [buy, sell, cooldown, buy, sell]"},
     {"input": "prices = [1]", "output": "0", "explain": None},
   ],
   "constraints": ["1 <= prices.length <= 5000", "0 <= prices[i] <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public int maxProfit(int[] prices) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxProfit(self, prices: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "maxProfit", "args": ["prices"], "arg_types": {"prices": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"prices": pr}, cooldown(pr), vis) for pr, vis in [
     ([1, 2, 3, 0, 2], True), ([1], True), ([2, 1], False), ([1, 2, 4], False),
     ([6, 1, 3, 2, 4, 7], False), ([1, 2, 1, 2, 1, 2], False), ([1, 4, 2, 7], False),
     *[([rng.randint(0, 1000) for _ in range(n)], False) for n in (8, 20, 100)],
     ([rng.randint(0, 1000) for _ in range(5000)], False),
     (list(range(1000, -1, -1)) * 4 + [0] * 996, False),
     ([(i % 3) * 300 for i in range(5000)], False),
     ([rng.choice([0, 1000]) for _ in range(5000)], False)]],
 "hints": [
   "Summing every price rise ignores the cooldown. Track what state you are in at the end "
   "of each day: <em>holding</em> a tank, <em>just sold</em> today, or <em>resting</em> "
   "(free to buy).",
   "hold = max(hold, rest - price) — keep holding, or buy today (only from rest). sold = "
   "hold + price — sell what you held. rest = max(rest, sold) — the day after a sale "
   "you can only rest. Compute all three from YESTERDAY's values.",
   "Start hold = -infinity, sold = rest = 0; update the three per price; answer max(sold, "
   "rest). O(n) time, O(1) space. (Memoised recursion over (day, holding) is the same DP "
   "top-down.)",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-2d", "viz_input": {"mode": "cooldown", "prices": [1, 2, 3, 0, 2, 5, 1]},
 "reference": {
   "java": """class Solution {
    public int maxProfit(int[] prices) {
        int hold = Integer.MIN_VALUE / 2, sold = 0, rest = 0;
        for (int p : prices) {
            int h = Math.max(hold, rest - p), s = hold + p, r = Math.max(rest, sold);
            hold = h;
            sold = s;
            rest = r;
        }
        return Math.max(sold, rest);
    }
}""",
   "python": """class Solution:
    def maxProfit(self, prices):
        hold, sold, rest = float("-inf"), 0, 0
        for p in prices:
            hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
        return max(sold, rest)""",
 },
 "wrong": {
   "note": "Ignores the cooldown and banks every price rise, which is only right when "
           "trades never have to sit back to back.",
   "java": """class Solution {
    public int maxProfit(int[] prices) {
        int profit = 0;
        for (int i = 1; i < prices.length; i++)
            if (prices[i] > prices[i - 1]) profit += prices[i] - prices[i - 1];
        return profit;
    }
}""",
 },
 "slow": {
   "note": naive_note("decides buy, sell or wait on every day"),
   "java": """class Solution {
    public int maxProfit(int[] prices) {
        return go(prices, 0, false);
    }

    private int go(int[] p, int i, boolean holding) {
        if (i >= p.length) return 0;
        int wait = go(p, i + 1, holding);
        if (holding) return Math.max(wait, p[i] + go(p, i + 2, false));
        return Math.max(wait, go(p, i + 1, true) - p[i]);
    }
}""",
 },
}


def change_case(amount, k, lo, hi, tries=400):
    """Random distinct coins whose combination count fits a signed 32-bit int."""
    for _ in range(tries):
        coins = rng.sample(range(lo, hi + 1), k)
        v = change(amount, coins)
        if 0 < v <= INT_MAX:
            return amount, coins
    raise AssertionError((amount, k, lo, hi))


CC2_CASES = [((5, [1, 2, 5]), True), ((3, [2]), True), ((10, [10]), True),
             ((0, [7]), False), ((7, [2, 4]), False), ((500, [3, 5, 7, 8, 9, 10, 11]), False),
             (change_case(100, 4, 1, 30), False), (change_case(1000, 6, 20, 200), False),
             (change_case(5000, 40, 100, 5000), False), (change_case(5000, 300, 600, 5000), False),
             (change_case(5000, 10, 50, 900), False),
             ((5000, list(range(4701, 5001))), False), ((4999, [2, 4, 6, 8]), False)]

M_COIN2 = {
 "id": "coin-change-ii",
 "limits": {"coins.length": [1, 300], "coins[i]": [1, 5000], "amount": [0, 5000]},
 "story": {
   "title": "Ballast Combinations",
   "brief": "<p>The last ships out must be trimmed precisely: their ballast has to add up "
            "to an exact mass, built from blocks of a few standard sizes, as many of each as "
            "needed.</p>"
            "<p>The loadmasters want every option on the table before they choose. In how "
            "many different <em>combinations</em> can the blocks make exactly "
            "<code>amount</code>? Order does not matter — two 2s and a 1 is one combination, "
            "however it is stacked.</p>",
   "directive": "Return the number of combinations that make up amount.",
   "reward": "Thousands of combinations for the flagship, and only one for the smallest "
             "lifeboat. The lifeboat's loadmaster finishes first."
 },
 "spec": {
   "statement": "<p>You are given an integer array <code>coins</code> representing coins of "
                "different denominations and an integer <code>amount</code> representing a "
                "total amount of money.</p>"
                "<p>Return <em>the number of combinations that make up that amount</em>. If "
                "that amount of money cannot be made up by any combination of the coins, "
                "return <code>0</code>.</p>"
                "<p>You may assume that you have an infinite number of each kind of coin. The "
                "answer is <strong>guaranteed</strong> to fit into a signed "
                "<strong>32-bit</strong> integer.</p>",
   "examples": [
     {"input": "amount = 5, coins = [1,2,5]", "output": "4",
      "explain": "5 = 5, 5 = 2 + 2 + 1, 5 = 2 + 1 + 1 + 1, 5 = 1 + 1 + 1 + 1 + 1"},
     {"input": "amount = 3, coins = [2]", "output": "0",
      "explain": "The amount of 3 cannot be made up just with coins of 2."},
     {"input": "amount = 10, coins = [10]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= coins.length <= 300", "1 <= coins[i] <= 5000",
                   "All the values of coins are unique.", "0 <= amount <= 5000"],
 },
 "starters": {
   "java": "class Solution {\n    public int change(int amount, int[] coins) {\n        \n    }\n}",
   "python": "class Solution:\n    def change(self, amount: int, coins: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "change", "args": ["amount", "coins"],
           "arg_types": {"amount": "int", "coins": "int[]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"amount": a, "coins": c}, change(a, c), vis) for (a, c), vis in CC2_CASES],
 "hints": [
   "Looping over amounts and trying every coin for each counts <em>orders</em>: 1 + 2 + 2 "
   "and 2 + 1 + 2 would be different. To count combinations, decide coin by coin.",
   "ways[a] = number of ways to make a with the coins considered so far. Process one coin "
   "at a time: for that coin c, every way to make a - c extends to a way to make a. Doing "
   "all amounts for coin 1 before touching coin 2 means each combination is built in one "
   "fixed order.",
   "ways = [1] + [0] * amount; for c in coins: for a in c..amount: ways[a] += ways[a - c]. "
   "Return ways[amount]. O(amount × coins) time, O(amount) space. (Plain recursion over "
   "\"use this coin again or move to the next\" is exponential.)",
 ],
 "complexity": {"time": "O(amount · coins)", "space": "O(amount)"},
 "viz": "dp-2d", "viz_input": {"mode": "coin2", "coins": [1, 2, 5], "amount": 5},
 "reference": {
   "java": """class Solution {
    public int change(int amount, int[] coins) {
        int[] ways = new int[amount + 1];
        ways[0] = 1;
        for (int c : coins)
            for (int a = c; a <= amount; a++)
                ways[a] += ways[a - c];
        return ways[amount];
    }
}""",
   "python": """class Solution:
    def change(self, amount, coins):
        ways = [1] + [0] * amount
        for c in coins:
            for a in range(c, amount + 1):
                ways[a] += ways[a - c]
        return ways[amount]""",
 },
 "wrong": {
   "note": "Loops amounts on the outside and coins on the inside, which counts ordered "
           "sequences (permutations) instead of combinations.",
   "java": """class Solution {
    public int change(int amount, int[] coins) {
        int[] ways = new int[amount + 1];
        ways[0] = 1;
        for (int a = 1; a <= amount; a++)
            for (int c : coins)
                if (c <= a) ways[a] += ways[a - c];
        return ways[amount];
    }
}""",
 },
 "slow": {
   "note": naive_note("chooses, for each coin, to use it again or move on"),
   "java": """class Solution {
    public int change(int amount, int[] coins) {
        return go(coins, 0, amount);
    }

    private int go(int[] coins, int i, int left) {
        if (left == 0) return 1;
        if (i == coins.length || left < 0) return 0;
        return go(coins, i, left - coins[i]) + go(coins, i + 1, left);
    }
}""",
 },
}


def ts_case(n, hi, total_cap=1000):
    while True:
        nums = [rng.randint(0, hi) for _ in range(n)]
        if sum(nums) <= total_cap:
            return nums


TS_CASES = [(([1, 1, 1, 1, 1], 3), True), (([1], 1), True), (([1], 2), False), (([1], -1), False),
            (([0, 0, 0, 0, 0, 0, 0, 0, 1], 1), False), (([1000], -1000), False), (([1, 2, 1], 0), False),
            (([2, 3], 0), False), (([7, 9, 3, 8, 0, 2, 4, 8, 3, 9], 0), False),
            *[((ts_case(n, hi), tg), False) for n, hi, tg in ((10, 20, 5), (15, 60, -12), (20, 50, 7))],
            ((ts_case(20, 50), 0), False), (([1] * 20, 0), False), (([0] * 20, 0), False),
            (([50] * 20, 999), False), (([25] * 20, -100), False), ((ts_case(20, 100), 37), False)]

M_TARGET = {
 "id": "target-sum",
 "limits": {"nums.length": [1, 20], "nums[i]": [0, 1000], "target": [-1000, 1000]},
 "story": {
   "title": "Thruster Signs",
   "brief": "<p>A lifeboat's manoeuvring thrusters can each be fired forwards or backwards, "
            "and each has a fixed impulse. Every thruster must fire exactly once — the "
            "pilots have no time to be selective.</p>"
            "<p>To dock, the boat needs a net impulse of exactly <code>target</code>. In how "
            "many ways can the pilots assign a direction (<code>+</code> or <code>-</code>) to "
            "every thruster so that the signed impulses add up to <code>target</code>?</p>",
   "directive": "Return the number of sign assignments whose sum equals target.",
   "reward": "Five firing patterns dock the test boat. The pilots memorise the first and "
             "never need the others."
 },
 "spec": {
   "statement": "<p>You are given an integer array <code>nums</code> and an integer "
                "<code>target</code>.</p>"
                "<p>You want to build an <strong>expression</strong> out of nums by adding one "
                "of the symbols <code>'+'</code> and <code>'-'</code> before each integer in "
                "nums and then concatenate all the integers.</p>"
                "<ul><li>For example, if <code>nums = [2, 1]</code>, you can add a "
                "<code>'+'</code> before <code>2</code> and a <code>'-'</code> before "
                "<code>1</code> and concatenate them to build the expression "
                "<code>\"+2-1\"</code>.</li></ul>"
                "<p>Return the number of different <strong>expressions</strong> that you can "
                "build, which evaluates to <code>target</code>.</p>",
   "examples": [
     {"input": "nums = [1,1,1,1,1], target = 3", "output": "5",
      "explain": "-1 + 1 + 1 + 1 + 1 = 3, +1 - 1 + 1 + 1 + 1 = 3, +1 + 1 - 1 + 1 + 1 = 3, "
                 "+1 + 1 + 1 - 1 + 1 = 3, +1 + 1 + 1 + 1 - 1 = 3."},
     {"input": "nums = [1], target = 1", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 20", "0 <= nums[i] <= 1000", "0 <= sum(nums[i]) <= 1000",
                   "-1000 <= target <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public int findTargetSumWays(int[] nums, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def findTargetSumWays(self, nums: List[int], target: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findTargetSumWays", "args": ["nums", "target"],
           "arg_types": {"nums": "int[]", "target": "int"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}},
 "tests": [t({"nums": a, "target": tg}, target_sum(a, tg), vis) for (a, tg), vis in TS_CASES],
 "hints": [
   "Trying all 2^n sign patterns works here (n <= 20 is about a million), but the sums "
   "repeat a lot: what matters after choosing signs for the first i numbers is only the "
   "running total, and it lies between -1000 and 1000.",
   "Keep a map from running total to the number of ways to reach it. For each number x, "
   "every total s splits into s + x and s - x. A zero doubles the count — +0 and -0 are "
   "different expressions.",
   "Or turn it into subset sum: if P is the set of + numbers, sum(P) = (total + target) / 2. "
   "That needs total + target to be even and non-negative — otherwise the answer is 0. "
   "Count subsets with that sum with a 1-D table, iterating sums downward. O(n · total).",
 ],
 "complexity": {"time": "O(n · sum)", "space": "O(sum)"},
 "viz": "dp-2d", "viz_input": {"mode": "target", "nums": [1, 1, 2, 1], "target": 1},
 "reference": {
   "java": """class Solution {
    public int findTargetSumWays(int[] nums, int target) {
        int total = 0;
        for (int x : nums) total += x;
        if (Math.abs(target) > total || (total + target) % 2 != 0) return 0;
        int need = (total + target) / 2;
        int[] ways = new int[need + 1];
        ways[0] = 1;
        for (int x : nums)
            for (int s = need; s >= x; s--)
                ways[s] += ways[s - x];
        return ways[need];
    }
}""",
   "python": """class Solution:
    def findTargetSumWays(self, nums, target):
        ways = {0: 1}
        for x in nums:
            nxt = {}
            for s, w in ways.items():
                nxt[s + x] = nxt.get(s + x, 0) + w
                nxt[s - x] = nxt.get(s - x, 0) + w
            ways = nxt
        return ways.get(target, 0)""",
 },
 "wrong": {
   "note": "Uses the subset-sum shortcut without checking that total + target is even and "
           "reachable, so odd cases such as nums = [1], target = 2 count a subset anyway.",
   "java": """class Solution {
    public int findTargetSumWays(int[] nums, int target) {
        int total = 0;
        for (int x : nums) total += x;
        int need = Math.max(0, (total + target) / 2);
        int[] ways = new int[Math.max(need, total) + 1];
        ways[0] = 1;
        for (int x : nums)
            for (int s = ways.length - 1; s >= x; s--)
                ways[s] += ways[s - x];
        return ways[need];
    }
}""",
 },
}


IL_EX1 = ("aabcc", "dbbca", "aadbbcbcac")
IL_A = "a" * 100
IL_R1, IL_R2 = rstr(100, "ab"), rstr(100, "ab")
IL_MERGE = shuffle_merge(IL_R1, IL_R2)


def corrupt(s, alpha="ab"):
    i = rng.randrange(len(s))
    return s[:i] + ("b" if s[i] == "a" else "a") + s[i + 1:]


IL_CASES = [(IL_EX1, True), (("aabcc", "dbbca", "aadbbbaccc"), True), (("", "", ""), True),
            (("a", "", "a"), False), (("", "b", "a"), False), (("a", "b", "ab"), False),
            (("a", "b", "ba"), False), (("a", "b", "aa"), False), (("ab", "bc", "bbac"), False),
            (("aa", "ab", "aaba"), False), (("abc", "", "ab"), False),
            *[((a, b, shuffle_merge(a, b)), False) for a, b in ((rstr(5, "ab"), rstr(6, "ab")),
                                                              (rstr(30, "abc"), rstr(20, "abc")))],
            ((rstr(12, "ab"), rstr(12, "ab"), rstr(24, "ab")), False),
            ((IL_R1, IL_R2, IL_MERGE), False), ((IL_R1, IL_R2, corrupt(IL_MERGE)), False),
            ((IL_A, IL_A, "a" * 199 + "b"), False), ((IL_A, IL_A, "a" * 200), False)]

M_INTERLEAVE = {
 "id": "interleaving-string",
 "limits": {"s1.length": [0, 100], "s2.length": [0, 100], "s3.length": [0, 200]},
 "story": {
   "title": "Merged Transmissions",
   "brief": "<p>Two evacuation fleets share one surviving relay, and their transmissions "
            "come through it interleaved: the relay takes the next glyph from one fleet or "
            "the other as it pleases, but never reorders a fleet's own glyphs.</p>"
            "<p>Given fleet one's message <code>s1</code>, fleet two's message "
            "<code>s2</code> and the relay's output <code>s3</code>, decide whether "
            "<code>s3</code> really is an interleaving of the two — every glyph of both, "
            "each fleet's glyphs in their original order.</p>",
   "directive": "Return true if s3 is formed by interleaving s1 and s2.",
   "reward": "One relay output fails the check: a glyph that belongs to neither fleet. The "
             "relay was not as quiet as everyone thought."
 },
 "spec": {
   "statement": "<p>Given strings <code>s1</code>, <code>s2</code>, and <code>s3</code>, find "
                "whether <code>s3</code> is formed by an <strong>interleaving</strong> of "
                "<code>s1</code> and <code>s2</code>.</p>"
                "<p>An <strong>interleaving</strong> of two strings <code>s</code> and "
                "<code>t</code> is a configuration where <code>s</code> and <code>t</code> "
                "are divided into substrings such that the substrings of <code>s</code> and "
                "of <code>t</code> appear alternately, in order, and together make up "
                "the result — every character of both, each string's characters kept in "
                "their original order.</p>",
   "examples": [
     {"input": 's1 = "aabcc", s2 = "dbbca", s3 = "aadbbcbcac"', "output": "true",
      "explain": 'Split s1 into "aa" + "bc" + "c" and s2 into "dbbc" + "a"; interleaving them '
                 'gives "aa" + "dbbc" + "bc" + "a" + "c" = "aadbbcbcac".'},
     {"input": 's1 = "aabcc", s2 = "dbbca", s3 = "aadbbbaccc"', "output": "false",
      "explain": "It is impossible to interleave s2 with any other string to obtain s3."},
     {"input": 's1 = "", s2 = "", s3 = ""', "output": "true", "explain": None},
   ],
   "constraints": ["0 <= s1.length, s2.length <= 100", "0 <= s3.length <= 200",
                   "s1, s2, and s3 consist of lowercase English letters."],
 },
 "starters": {
   "java": "class Solution {\n    public boolean isInterleave(String s1, String s2, String s3) {\n        \n    }\n}",
   "python": "class Solution:\n    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "isInterleave", "args": ["s1", "s2", "s3"],
           "arg_types": {"s1": "string", "s2": "string", "s3": "string"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"s1": a, "s2": b, "s3": c}, interleave(a, b, c), vis) for (a, b, c), vis in IL_CASES],
 "hints": [
   "Taking the next glyph from s1 whenever it matches is greedy and fails when both "
   "strings could supply the same letter. When both match you have to keep both options "
   "open.",
   "Notice that after using i glyphs of s1 and j of s2 you are always at position i + j of "
   "s3 — so the state is just (i, j). ok[i][j] = \"the first i of s1 and first j of s2 "
   "interleave to the first i + j of s3\". Exploring the choices recursively without "
   "remembering states is exponential.",
   "If len(s1) + len(s2) != len(s3) return false. ok[0][0] = true; ok[i][j] = (ok[i-1][j] and "
   "s1[i-1] == s3[i+j-1]) or (ok[i][j-1] and s2[j-1] == s3[i+j-1]). Return ok[n][m]. "
   "O(n · m) time; one row suffices for O(m) space.",
 ],
 "complexity": {"time": "O(n · m)", "space": "O(m)"},
 "viz": "dp-2d", "viz_input": {"mode": "interleave", "s1": "aab", "s2": "abc", "s3": "aabacb"},
 "reference": {
   "java": """class Solution {
    public boolean isInterleave(String s1, String s2, String s3) {
        int n = s1.length(), m = s2.length();
        if (n + m != s3.length()) return false;
        boolean[] ok = new boolean[m + 1];
        for (int i = 0; i <= n; i++)
            for (int j = 0; j <= m; j++) {
                if (i == 0 && j == 0) { ok[0] = true; continue; }
                boolean fromS1 = i > 0 && ok[j] && s1.charAt(i - 1) == s3.charAt(i + j - 1);
                boolean fromS2 = j > 0 && ok[j - 1] && s2.charAt(j - 1) == s3.charAt(i + j - 1);
                ok[j] = fromS1 || fromS2;
            }
        return ok[m];
    }
}""",
   "python": """class Solution:
    def isInterleave(self, s1, s2, s3):
        n, m = len(s1), len(s2)
        if n + m != len(s3):
            return False
        ok = [[False] * (m + 1) for _ in range(n + 1)]
        ok[0][0] = True
        for i in range(n + 1):
            for j in range(m + 1):
                if i and ok[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
                    ok[i][j] = True
                if j and ok[i][j - 1] and s2[j - 1] == s3[i + j - 1]:
                    ok[i][j] = True
        return ok[n][m]""",
 },
 "wrong": {
   "note": "Greedy: takes the next glyph from s1 whenever it matches, and only then tries "
           "s2 — never backing up when that choice leads nowhere.",
   "java": """class Solution {
    public boolean isInterleave(String s1, String s2, String s3) {
        if (s1.length() + s2.length() != s3.length()) return false;
        int i = 0, j = 0;
        for (int k = 0; k < s3.length(); k++) {
            char c = s3.charAt(k);
            if (i < s1.length() && s1.charAt(i) == c) i++;
            else if (j < s2.length() && s2.charAt(j) == c) j++;
            else return false;
        }
        return true;
    }
}""",
 },
 "slow": {
   "note": naive_note("tries taking the next glyph from s1 and from s2"),
   "java": """class Solution {
    public boolean isInterleave(String s1, String s2, String s3) {
        if (s1.length() + s2.length() != s3.length()) return false;
        return go(s1, s2, s3, 0, 0);
    }

    private boolean go(String a, String b, String c, int i, int j) {
        if (i + j == c.length()) return true;
        char x = c.charAt(i + j);
        return (i < a.length() && a.charAt(i) == x && go(a, b, c, i + 1, j))
            || (j < b.length() && b.charAt(j) == x && go(a, b, c, i, j + 1));
    }
}""",
 },
}


LIP_EX1 = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]
LIP_EX2 = [[3, 4, 5], [3, 2, 6], [2, 2, 1]]

M_LIP = {
 "id": "longest-increasing-path-in-a-matrix",
 "limits": {"matrix.length": [1, 200], "matrix[i]": [0, INT_MAX]},
 "story": {
   "title": "The Climb Out",
   "brief": "<p>Space near the fold is not flat yet, but it is sagging. Survey drones map "
            "the local curvature as a grid of values; a ship can only climb out of the sag "
            "by moving to a neighbouring cell (up, down, left, right) of strictly greater "
            "value, never diagonally and never off the map.</p>"
            "<p>The longer the climb, the more speed a ship gathers for the jump. What is "
            "the length of the longest strictly increasing path anywhere in the grid?</p>",
   "directive": "Return the length of the longest strictly increasing path in the matrix.",
   "reward": "The longest climb winds through the grid like a coiled spring — it backs up "
             "and turns far more than any straight route would. Two ships ride it out."
 },
 "spec": {
   "statement": "<p>Given an <code>m x n</code> integers <code>matrix</code>, return <em>the "
                "length of the longest increasing path in</em> <code>matrix</code>.</p>"
                "<p>From each cell, you can either move in four directions: left, right, up, "
                "or down. You <strong>may not</strong> move <strong>diagonally</strong> or "
                "move <strong>outside the boundary</strong> (i.e., wrap-around is not "
                "allowed).</p>",
   "examples": [
     {"input": "matrix = [[9,9,4],[6,6,8],[2,1,1]]", "output": "4",
      "explain": "The longest increasing path is [1, 2, 6, 9]."},
     {"input": "matrix = [[3,4,5],[3,2,6],[2,2,1]]", "output": "4",
      "explain": "The longest increasing path is [3, 4, 5, 6]. Moving diagonally is not allowed."},
     {"input": "matrix = [[1]]", "output": "1", "explain": None},
   ],
   "constraints": ["m == matrix.length", "n == matrix[i].length", "1 <= m, n <= 200",
                   "0 <= matrix[i][j] <= 2^31 - 1"],
 },
 "starters": {
   "java": "class Solution {\n    public int longestIncreasingPath(int[][] matrix) {\n        \n    }\n}",
   "python": "class Solution:\n    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "longestIncreasingPath", "args": ["matrix"],
           "arg_types": {"matrix": "int[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"matrix": m}, lip(m), vis) for m, vis in [
     (LIP_EX1, True), (LIP_EX2, True), ([[1]], True), ([[1, 2]], False), ([[2], [1]], False),
     ([[7, 7], [7, 7]], False), ([[1, 2, 3], [6, 5, 4], [7, 8, 9]], False),
     (spiral_matrix(4), False),
     *[([[rng.randint(0, hi) for _ in range(C)] for _ in range(R)], False)
       for R, C, hi in ((5, 6, 9), (12, 9, 50), (30, 30, INT_MAX))],
     ([[rng.randint(0, INT_MAX) for _ in range(200)] for _ in range(200)], False),
     (snake_matrix(200, 200), False), (spiral_matrix(200), False),
     ([[5] * 200 for _ in range(200)], False),
     ([[rng.randint(0, 3) for _ in range(200)] for _ in range(200)], False)]],
 "hints": [
   "The longest path starting at a cell is 1 + the longest path starting at its best "
   "higher neighbour. A DP that only looks right and down misses paths that turn back.",
   "Because every step goes strictly uphill, a path can never revisit a cell — there are "
   "no cycles. So the value \"longest path from (r, c)\" never changes: compute it once "
   "and cache it. Without the cache, a DFS from every cell re-walks the same climb over "
   "and over.",
   "best[r][c] = 0 means unknown. dfs(r, c): if cached, return it; else 1 + max(dfs(nb)) over "
   "neighbours with a greater value; store and return. Answer: max over all cells. Every "
   "cell is computed once: O(m · n). (Alternatively, process cells in order of value.)",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n)"},
 "viz": "dp-2d", "viz_input": {"mode": "lip", "matrix": LIP_EX1},
 "reference": {
   "java": """class Solution {
    private int[][] m, best;

    public int longestIncreasingPath(int[][] matrix) {
        m = matrix;
        best = new int[m.length][m[0].length];
        int out = 0;
        for (int r = 0; r < m.length; r++)
            for (int c = 0; c < m[0].length; c++)
                out = Math.max(out, dfs(r, c));
        return out;
    }

    private int dfs(int r, int c) {
        if (best[r][c] != 0) return best[r][c];
        int v = 1;
        if (r > 0 && m[r - 1][c] > m[r][c]) v = Math.max(v, 1 + dfs(r - 1, c));
        if (r + 1 < m.length && m[r + 1][c] > m[r][c]) v = Math.max(v, 1 + dfs(r + 1, c));
        if (c > 0 && m[r][c - 1] > m[r][c]) v = Math.max(v, 1 + dfs(r, c - 1));
        if (c + 1 < m[0].length && m[r][c + 1] > m[r][c]) v = Math.max(v, 1 + dfs(r, c + 1));
        return best[r][c] = v;
    }
}""",
   "python": """class Solution:
    def longestIncreasingPath(self, matrix):
        R, C = len(matrix), len(matrix[0])
        best = [[1] * C for _ in range(R)]
        cells = sorted(((matrix[r][c], r, c) for r in range(R) for c in range(C)), reverse=True)
        for v, r, c in cells:
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < R and 0 <= nc < C and matrix[nr][nc] > v and best[nr][nc] + 1 > best[r][c]:
                    best[r][c] = best[nr][nc] + 1
        return max(max(row) for row in best)""",
 },
 "wrong": {
   "note": "Fills a DP in scan order looking only at the cells above and to the left, so it "
           "can only follow paths that move right and down.",
   "java": """class Solution {
    public int longestIncreasingPath(int[][] matrix) {
        int R = matrix.length, C = matrix[0].length, out = 0;
        int[][] up = new int[R][C], down = new int[R][C];
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                up[r][c] = down[r][c] = 1;
                if (r > 0 && matrix[r - 1][c] < matrix[r][c]) up[r][c] = Math.max(up[r][c], up[r - 1][c] + 1);
                if (c > 0 && matrix[r][c - 1] < matrix[r][c]) up[r][c] = Math.max(up[r][c], up[r][c - 1] + 1);
                if (r > 0 && matrix[r - 1][c] > matrix[r][c]) down[r][c] = Math.max(down[r][c], down[r - 1][c] + 1);
                if (c > 0 && matrix[r][c - 1] > matrix[r][c]) down[r][c] = Math.max(down[r][c], down[r][c - 1] + 1);
                out = Math.max(out, Math.max(up[r][c], down[r][c]));
            }
        return out;
    }
}""",
 },
 "slow": {
   "note": "Correct DFS, but with no cache: every cell re-walks its whole climb, so one long "
           "winding path costs O((m · n)²).",
   "java": """class Solution {
    private int[][] m;

    public int longestIncreasingPath(int[][] matrix) {
        m = matrix;
        int out = 0;
        for (int r = 0; r < m.length; r++)
            for (int c = 0; c < m[0].length; c++)
                out = Math.max(out, dfs(r, c));
        return out;
    }

    private int dfs(int r, int c) {
        int v = 1;
        if (r > 0 && m[r - 1][c] > m[r][c]) v = Math.max(v, 1 + dfs(r - 1, c));
        if (r + 1 < m.length && m[r + 1][c] > m[r][c]) v = Math.max(v, 1 + dfs(r + 1, c));
        if (c > 0 && m[r][c - 1] > m[r][c]) v = Math.max(v, 1 + dfs(r, c - 1));
        if (c + 1 < m[0].length && m[r][c + 1] > m[r][c]) v = Math.max(v, 1 + dfs(r, c + 1));
        return v;
    }
}""",
 },
}


def nd_case(slen, alpha, tlen, tries=300):
    """s random; t a random subsequence of s, so the count is >= 1 and fits 32 bits."""
    for _ in range(tries):
        s = rstr(slen, alpha)
        idx = sorted(rng.sample(range(slen), tlen))
        tt = "".join(s[i] for i in idx)
        if num_distinct(s, tt) <= INT_MAX:
            return s, tt
    raise AssertionError((slen, alpha, tlen))


ND_CASES = [(("rabbbit", "rabbit"), True), (("babgbag", "bag"), True), (("a", "b"), False),
            (("aaa", "a"), False), (("abc", "abcd"), False), (("aabb", "ab"), False),
            (("abcde", "ace"), False), (("bbbbb", "bb"), False),
            *[(nd_case(n, al, k), False) for n, al, k in ((20, "ab", 4), (60, "abc", 6), (300, "abcd", 6))],
            (nd_case(1000, LOWER, 8), False), (nd_case(1000, "ab", 1000), False),
            (nd_case(1000, LOWER, 800), False), (nd_case(1000, LOWER, 10), False),
            (("a" * 40 + "b" * 960, "a" * 20 + "c"), False),
            (("ab" * 500, "bab"), False)]
assert all(num_distinct(a, b) <= INT_MAX for (a, b), _ in ND_CASES)

M_DISTINCT = {
 "id": "distinct-subsequences",
 "limits": {"s.length": [1, 1000], "t.length": [1, 1000]},
 "story": {
   "title": "Echoes in the Record",
   "brief": "<p>A flattened station's last broadcast survives as one long, smeared glyph "
            "string. Somewhere in it is the station's call sign — but the smearing scattered "
            "its glyphs, so it can only be found as a <em>subsequence</em>: its glyphs in "
            "order, with anything in between.</p>"
            "<p>The more ways the call sign can be read out of the record, the more confident "
            "the archivists are that it is really there. Count the distinct ways: two "
            "readings differ if they use a different set of positions.</p>",
   "directive": "Return the number of distinct subsequences of s that equal t.",
   "reward": "Three readings in the test record; in the full broadcast, more than a million. "
             "The call sign is there. The station knew it was going, and kept saying its name."
 },
 "spec": {
   "statement": "<p>Given two strings <code>s</code> and <code>t</code>, return <em>the number "
                "of distinct <strong>subsequences</strong> of</em> <code>s</code> <em>which "
                "equals</em> <code>t</code>.</p>"
                "<p>The test cases are generated so that the answer fits on a 32-bit signed "
                "integer.</p>",
   "examples": [
     {"input": 's = "rabbbit", t = "rabbit"', "output": "3",
      "explain": 'There are 3 ways to choose which of the three b\'s in s to leave out.'},
     {"input": 's = "babgbag", t = "bag"', "output": "5", "explain": None},
   ],
   "constraints": ["1 <= s.length, t.length <= 1000", "s and t consist of English letters."],
 },
 "starters": {
   "java": "class Solution {\n    public int numDistinct(String s, String t) {\n        \n    }\n}",
   "python": "class Solution:\n    def numDistinct(self, s: str, t: str) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "numDistinct", "args": ["s", "t"],
           "arg_types": {"s": "string", "t": "string"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"s": a, "t": b}, num_distinct(a, b), vis) for (a, b), vis in ND_CASES],
 "hints": [
   "Counting occurrences of t as a contiguous substring is a different question — the "
   "glyphs may be spread out. Let ways[i][j] = number of ways the first j letters of t "
   "appear as a subsequence of the first i letters of s.",
   "The i-th letter of s can always be skipped: ways[i - 1][j]. If it equals the j-th letter "
   "of t it can also be used: + ways[i - 1][j - 1]. ways[i][0] = 1 (the empty t appears "
   "once), ways[0][j > 0] = 0. Plain recursion over use-or-skip is exponential.",
   "One row is enough if j runs DOWNWARD: ways[j] += ways[j - 1] whenever s[i] == t[j - 1]. "
   "O(|s| · |t|) time, O(|t|) space. In Java, intermediate cells can overflow int even when "
   "the final answer fits; since only additions are involved, wrapping int (or long) still "
   "ends on the right value.",
 ],
 "complexity": {"time": "O(|s| · |t|)", "space": "O(|t|)"},
 "viz": "dp-2d", "viz_input": {"mode": "distinct", "s": "babgbag", "t": "bag"},
 "reference": {
   "java": """class Solution {
    public int numDistinct(String s, String t) {
        int m = t.length();
        int[] ways = new int[m + 1];
        ways[0] = 1;
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            for (int j = m; j >= 1; j--)
                if (t.charAt(j - 1) == c) ways[j] += ways[j - 1];
        }
        return ways[m];
    }
}""",
   "python": """class Solution:
    def numDistinct(self, s, t):
        ways = [1] + [0] * len(t)
        for c in s:
            for j in range(len(t), 0, -1):
                if t[j - 1] == c:
                    ways[j] += ways[j - 1]
        return ways[-1]""",
 },
 "wrong": {
   "note": "Counts the places where t occurs as a contiguous substring of s, not as a "
           "subsequence.",
   "java": """class Solution {
    public int numDistinct(String s, String t) {
        int count = 0;
        for (int i = 0; i + t.length() <= s.length(); i++)
            if (s.startsWith(t, i)) count++;
        return count;
    }
}""",
 },
 "slow": {
   "note": naive_note("uses or skips every letter of s"),
   "java": """class Solution {
    public int numDistinct(String s, String t) {
        return go(s, t, 0, 0);
    }

    private int go(String s, String t, int i, int j) {
        if (j == t.length()) return 1;
        if (s.length() - i < t.length() - j) return 0;
        int ways = go(s, t, i + 1, j);
        if (s.charAt(i) == t.charAt(j)) ways += go(s, t, i + 1, j + 1);
        return ways;
    }
}""",
 },
}


ED_CASES = [(("horse", "ros"), True), (("intention", "execution"), True), (("", ""), False),
            (("", "abc"), False), (("abc", ""), False), (("a", "a"), False), (("kitten", "sitting"), False),
            (("abc", "cab"), False), (("sea", "eat"), False), (("plasma", "altruism"), False),
            *[((rstr(n, al), rstr(m, al)), False) for n, m, al in ((6, 8, "ab"), (40, 35, "abc"), (200, 220, LOWER))],
            ((rstr(500, "abcd"), rstr(500, "abcd")), False), (("a" * 500, "b" * 500), False),
            (("ab" * 250, "ba" * 250), False), ((rstr(500, LOWER), ""), False)]

M_EDIT = {
 "id": "edit-distance",
 "limits": {"word1.length": [0, 500], "word2.length": [0, 500]},
 "story": {
   "title": "Reconstruction",
   "brief": "<p>Text recovered from the flattened stations is close to the originals the "
            "colonies kept, but not identical: glyphs dropped, glyphs added, glyphs "
            "changed. The archivists score each recovery by how much repair it needs.</p>"
            "<p>A repair is one of three operations on a single glyph: insert one, delete "
            "one, or replace one with another. What is the minimum number of repairs that "
            "turns <code>word1</code> into <code>word2</code>?</p>",
   "directive": "Return the minimum number of insertions, deletions and replacements.",
   "reward": "Most recoveries need fewer than five repairs. One needs four hundred — it was "
             "not damaged at all. It was written by someone else."
 },
 "spec": {
   "statement": "<p>Given two strings <code>word1</code> and <code>word2</code>, return "
                "<em>the minimum number of operations required to convert <code>word1</code> "
                "to <code>word2</code></em>.</p>"
                "<p>You have the following three operations permitted on a word:</p>"
                "<ul><li>Insert a character</li><li>Delete a character</li>"
                "<li>Replace a character</li></ul>",
   "examples": [
     {"input": 'word1 = "horse", word2 = "ros"', "output": "3",
      "explain": "horse -> rorse (replace 'h' with 'r'), rorse -> rose (remove 'r'), "
                 "rose -> ros (remove 'e')."},
     {"input": 'word1 = "intention", word2 = "execution"', "output": "5",
      "explain": "intention -> inention (remove 't'), inention -> enention (replace 'i' "
                 "with 'e'), enention -> exention (replace 'n' with 'x'), exention -> "
                 "exection (replace 'n' with 'c'), exection -> execution (insert 'u')."},
   ],
   "constraints": ["0 <= word1.length, word2.length <= 500",
                   "word1 and word2 consist of lowercase English letters."],
 },
 "starters": {
   "java": "class Solution {\n    public int minDistance(String word1, String word2) {\n        \n    }\n}",
   "python": "class Solution:\n    def minDistance(self, word1: str, word2: str) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "minDistance", "args": ["word1", "word2"],
           "arg_types": {"word1": "string", "word2": "string"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"word1": a, "word2": b}, edit(a, b), vis) for (a, b), vis in ED_CASES],
 "hints": [
   "Comparing the words position by position only allows replacements; one insertion "
   "near the start shifts everything after it. Let D[i][j] = edits to turn the first i "
   "letters of word1 into the first j letters of word2.",
   "If word1[i - 1] == word2[j - 1], the last letters cost nothing: D[i - 1][j - 1]. "
   "Otherwise it is 1 + the best of: replace (D[i - 1][j - 1]), delete from word1 "
   "(D[i - 1][j]), insert into word1 (D[i][j - 1]). D[i][0] = i and D[0][j] = j.",
   "Fill the (n + 1) × (m + 1) table row by row; return the bottom-right cell. O(n · m) "
   "time, O(m) space with two rows. Plain recursion over the three choices is "
   "exponential.",
 ],
 "complexity": {"time": "O(n · m)", "space": "O(m)"},
 "viz": "dp-2d", "viz_input": {"mode": "edit", "a": "horse", "b": "ros"},
 "reference": {
   "java": """class Solution {
    public int minDistance(String word1, String word2) {
        int m = word2.length();
        int[] prev = new int[m + 1], cur = new int[m + 1];
        for (int j = 0; j <= m; j++) prev[j] = j;
        for (int i = 1; i <= word1.length(); i++) {
            cur[0] = i;
            for (int j = 1; j <= m; j++) {
                if (word1.charAt(i - 1) == word2.charAt(j - 1)) cur[j] = prev[j - 1];
                else cur[j] = 1 + Math.min(prev[j - 1], Math.min(prev[j], cur[j - 1]));
            }
            int[] t = prev;
            prev = cur;
            cur = t;
        }
        return prev[m];
    }
}""",
   "python": """class Solution:
    def minDistance(self, word1, word2):
        prev = list(range(len(word2) + 1))
        for i, a in enumerate(word1, 1):
            cur = [i]
            for j, b in enumerate(word2, 1):
                cur.append(prev[j - 1] if a == b else 1 + min(prev[j - 1], prev[j], cur[j - 1]))
            prev = cur
        return prev[-1]""",
 },
 "wrong": {
   "note": "Lines the words up from the left and counts mismatched positions plus the length "
           "difference — it never considers shifting by an insertion or deletion.",
   "java": """class Solution {
    public int minDistance(String word1, String word2) {
        int n = Math.min(word1.length(), word2.length()), diff = 0;
        for (int i = 0; i < n; i++) if (word1.charAt(i) != word2.charAt(i)) diff++;
        return diff + Math.abs(word1.length() - word2.length());
    }
}""",
 },
 "slow": {
   "note": naive_note("tries insert, delete and replace at every mismatch"),
   "java": """class Solution {
    public int minDistance(String word1, String word2) {
        return go(word1, word2, 0, 0);
    }

    private int go(String a, String b, int i, int j) {
        if (i == a.length()) return b.length() - j;
        if (j == b.length()) return a.length() - i;
        if (a.charAt(i) == b.charAt(j)) return go(a, b, i + 1, j + 1);
        return 1 + Math.min(go(a, b, i + 1, j + 1), Math.min(go(a, b, i + 1, j), go(a, b, i, j + 1)));
    }
}""",
 },
}

BB_CASES = [([3, 1, 5, 8], True), ([1, 5], True), ([7], False), ([0, 0, 0], False),
            ([9, 76, 64, 21], False), ([8, 2, 6, 8, 9, 8, 1, 4, 1, 5, 3, 0, 7, 7, 0, 4, 2, 2, 5], False),
            *[([rng.randint(0, 100) for _ in range(n)], False) for n in (6, 12, 40, 120)],
            ([rng.randint(0, 100) for _ in range(300)], False), ([100] * 300, False),
            ([rng.choice([0, 1, 100]) for _ in range(300)], False)]

M_BURST = {
 "id": "burst-balloons",
 "limits": {"nums.length": [1, 300], "nums[i]": [0, 100]},
 "story": {
   "title": "Venting Order",
   "brief": "<p>A row of pressure domes stands on a moon in the fold's path, and before it "
            "arrives they will be vented one by one to power the last launch. Venting a dome "
            "releases energy equal to its own pressure times the pressures of its current "
            "neighbours — the nearest domes still standing on either side, or 1 past either "
            "end of the row.</p>"
            "<p>Once vented, a dome is gone and its neighbours become neighbours of each "
            "other. Choose the venting order that releases the most total energy.</p>",
   "directive": "Return the maximum coins you can collect by bursting all the balloons.",
   "reward": "The best order vents the weakest domes first and saves the strongest for last, "
             "so they multiply each other. The launch gets enough power to spare."
 },
 "spec": {
   "statement": "<p>You are given <code>n</code> balloons, indexed from <code>0</code> to "
                "<code>n - 1</code>. Each balloon is painted with a number on it represented "
                "by an array <code>nums</code>. You are asked to burst all the balloons. If "
                "you burst the <code>i<sup>th</sup></code> balloon, you will get "
                "<code>nums[i - 1] * nums[i] * nums[i + 1]</code> coins. If <code>i - 1</code> "
                "or <code>i + 1</code> goes out of bounds of the array, then treat it as if "
                "there is a balloon with a <code>1</code> painted on it.</p>"
                "<p>Return <em>the maximum coins you can collect by bursting the balloons "
                "wisely</em>.</p>",
   "examples": [
     {"input": "nums = [3,1,5,8]", "output": "167",
      "explain": "nums = [3,1,5,8] --> [3,5,8] --> [3,8] --> [8] --> []. "
                 "coins = 3*1*5 + 3*5*8 + 1*3*8 + 1*8*1 = 167."},
     {"input": "nums = [1,5]", "output": "10", "explain": None},
   ],
   "constraints": ["n == nums.length", "1 <= n <= 300", "0 <= nums[i] <= 100"],
 },
 "starters": {
   "java": "class Solution {\n    public int maxCoins(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxCoins(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "maxCoins", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 60},
           "time_limit_ms": {"java": 1000, "python": 10000}},
 "tests": [t({"nums": a}, burst(a), vis) for a, vis in BB_CASES],
 "hints": [
   "Thinking about which balloon to burst FIRST gets messy: after it pops, its neighbours "
   "change and the two sides are no longer independent. Bursting the smallest first is "
   "just a guess, and it is wrong.",
   "Think about which balloon in a range bursts LAST. If k is the last to go between "
   "walls lo and hi (exclusive), its neighbours at that moment are exactly lo and hi, and "
   "the balloons left of k and right of k are independent subproblems.",
   "Pad nums with 1 at both ends. dp[lo][hi] = max over lo < k < hi of nums[lo]·nums[k]·nums[hi] "
   "+ dp[lo][k] + dp[k][hi], filled by increasing interval width. Answer dp[0][n + 1]. "
   "O(n³) time, O(n²) space.",
 ],
 "complexity": {"time": "O(n³)", "space": "O(n²)"},
 "viz": "dp-2d", "viz_input": {"mode": "burst", "nums": [3, 1, 5, 8]},
 "reference": {
   "java": """class Solution {
    public int maxCoins(int[] nums) {
        int n = nums.length + 2;
        int[] a = new int[n];
        a[0] = a[n - 1] = 1;
        for (int i = 0; i < nums.length; i++) a[i + 1] = nums[i];
        int[][] dp = new int[n][n];
        for (int gap = 2; gap < n; gap++)
            for (int lo = 0; lo + gap < n; lo++) {
                int hi = lo + gap, best = 0;
                for (int k = lo + 1; k < hi; k++)
                    best = Math.max(best, a[lo] * a[k] * a[hi] + dp[lo][k] + dp[k][hi]);
                dp[lo][hi] = best;
            }
        return dp[0][n - 1];
    }
}""",
   "python": """class Solution:
    def maxCoins(self, nums):
        a = [1] + nums + [1]
        n = len(a)
        dp = [[0] * n for _ in range(n)]
        for gap in range(2, n):
            for lo in range(n - gap):
                hi = lo + gap
                ends = a[lo] * a[hi]
                row = dp[lo]
                best = 0
                for k in range(lo + 1, hi):
                    v = ends * a[k] + row[k] + dp[k][hi]
                    if v > best:
                        best = v
                row[hi] = best
        return dp[0][n - 1]""",
 },
 "wrong": {
   "note": "Greedy: always bursts the balloon with the smallest number next. Sensible-sounding, "
           "but a small balloon is sometimes worth keeping as a neighbour.",
   "java": """import java.util.*;

class Solution {
    public int maxCoins(int[] nums) {
        List<Integer> b = new ArrayList<>();
        for (int x : nums) b.add(x);
        int total = 0;
        while (!b.isEmpty()) {
            int k = 0;
            for (int i = 1; i < b.size(); i++) if (b.get(i) < b.get(k)) k = i;
            int left = k > 0 ? b.get(k - 1) : 1, right = k + 1 < b.size() ? b.get(k + 1) : 1;
            total += left * b.get(k) * right;
            b.remove(k);
        }
        return total;
    }
}""",
 },
 "slow": {
   "note": "Correct, but tries every balloon as the next to burst, recursing on what is left "
           "— factorially many orders.",
   "java": """import java.util.*;

class Solution {
    public int maxCoins(int[] nums) {
        List<Integer> b = new ArrayList<>();
        for (int x : nums) b.add(x);
        return go(b);
    }

    private int go(List<Integer> b) {
        if (b.isEmpty()) return 0;
        int best = 0;
        for (int k = 0; k < b.size(); k++) {
            int left = k > 0 ? b.get(k - 1) : 1, right = k + 1 < b.size() ? b.get(k + 1) : 1;
            int v = b.remove(k);
            best = Math.max(best, left * v * right + go(b));
            b.add(k, v);
        }
        return best;
    }
}""",
 },
}


def rx_case(s, p):
    assert 1 <= len(s) <= 20 and 1 <= len(p) <= 20, (s, p)
    return s, p


RX_CASES = [(("aa", "a"), True), (("aa", "a*"), True), (("ab", ".*"), True),
            (("aab", "c*a*b"), False), (("mississippi", "mis*is*p*."), False),
            (("mississippi", "mis*is*ip*."), False), (("a", "ab*"), False), (("ab", ".*c"), False),
            (("aaa", "a*a"), False), (("aaa", "ab*a*c*a"), False), (("a", ".*..a*"), False),
            (("bbbba", ".*a*a"), False), (("ab", ".*.."), False), (("a", "a*a*a*a*"), False),
            (("aaaaaaaaaaaaaaaaaaab", "a*a*a*a*a*a*a*a*a*c"), False),
            *[(rx_case(s_, pattern_for(s_)), False) for s_ in (rstr(10, "ab"), rstr(15, "abc"), rstr(20, "ab"))],
            *[(rx_case(rstr(rng.randint(5, 20), "ab"), rand_pattern("ab", rng.randint(4, 20))), False)
              for _ in range(4)]]

M_REGEX = {
 "id": "regular-expression-matching",
 "limits": {"s.length": [1, 20], "p.length": [1, 20]},
 "story": {
   "title": "The Last Filter",
   "brief": "<p>The light-speed ship can carry only so many, and its boarding system admits "
            "passengers by matching their identity strings against a pattern. The pattern "
            "language is tiny: a letter matches itself, <code>'.'</code> matches any single "
            "letter, and <code>'*'</code> means \"zero or more of the thing just before "
            "me\".</p>"
            "<p>The match must cover the <em>entire</em> identity string, not just part of "
            "it. Implement the matcher the boarding system will run.</p>",
   "directive": "Return true if the pattern p matches the whole string s.",
   "reward": "The filter admits exactly the passengers on the list — including the three "
             "whose identities match only because a star may stand for nothing at all."
 },
 "spec": {
   "statement": "<p>Given an input string <code>s</code> and a pattern <code>p</code>, "
                "implement regular expression matching with support for <code>'.'</code> "
                "and <code>'*'</code> where:</p>"
                "<ul><li><code>'.'</code> Matches any single character.</li>"
                "<li><code>'*'</code> Matches zero or more of the preceding element.</li></ul>"
                "<p>The matching should cover the <strong>entire</strong> input string (not "
                "partial).</p>",
   "examples": [
     {"input": 's = "aa", p = "a"', "output": "false",
      "explain": '"a" does not match the entire string "aa".'},
     {"input": 's = "aa", p = "a*"', "output": "true",
      "explain": "'*' means zero or more of the preceding element, 'a'. By repeating 'a' "
                 'once, it becomes "aa".'},
     {"input": 's = "ab", p = ".*"', "output": "true",
      "explain": '".*" means "zero or more (*) of any character (.)".'},
   ],
   "constraints": ["1 <= s.length <= 20", "1 <= p.length <= 20",
                   "s contains only lowercase English letters.",
                   "p contains only lowercase English letters, '.', and '*'.",
                   "It is guaranteed for each appearance of the character '*', there will be "
                   "a previous valid character to match."],
 },
 "starters": {
   "java": "class Solution {\n    public boolean isMatch(String s, String p) {\n        \n    }\n}",
   "python": "class Solution:\n    def isMatch(self, s: str, p: str) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "isMatch", "args": ["s", "p"],
           "arg_types": {"s": "string", "p": "string"}, "compare": "exact"},
 "tests": [t({"s": a, "p": b}, regex(a, b), vis) for (a, b), vis in RX_CASES],
 "hints": [
   "Work from the front. If the next pattern element is NOT followed by '*', it must match "
   "s's next letter exactly (or be '.'), and both advance. The interesting case is "
   "\"x*\": it may match zero letters or several.",
   "For \"x*\" try both: skip it entirely (zero copies: move the pattern on by 2), or, if "
   "x matches s's next letter, consume that letter and stay on the same \"x*\". Forgetting "
   "the zero-copies option breaks patterns like \"c*a*b\" on \"aab\".",
   "Memoise on (i, j) — or fill ok[i][j] = \"s[i:] matches p[j:]\" backwards from "
   "ok[len(s)][len(p)] = true: first = i < len(s) and p[j] in (s[i], '.'); if p[j + 1] == "
   "'*': ok[i][j] = ok[i][j + 2] or (first and ok[i + 1][j]); else ok[i][j] = first and "
   "ok[i + 1][j + 1]. O(|s| · |p|).",
 ],
 "complexity": {"time": "O(|s| · |p|)", "space": "O(|s| · |p|)"},
 "viz": "dp-2d", "viz_input": {"mode": "regex", "s": "aab", "p": "c*a*b"},
 "reference": {
   "java": """class Solution {
    public boolean isMatch(String s, String p) {
        int m = s.length(), n = p.length();
        boolean[][] ok = new boolean[m + 1][n + 1];
        ok[m][n] = true;
        for (int i = m; i >= 0; i--)
            for (int j = n - 1; j >= 0; j--) {
                boolean first = i < m && (p.charAt(j) == s.charAt(i) || p.charAt(j) == '.');
                if (j + 1 < n && p.charAt(j + 1) == '*')
                    ok[i][j] = ok[i][j + 2] || (first && ok[i + 1][j]);
                else
                    ok[i][j] = first && ok[i + 1][j + 1];
            }
        return ok[0][0];
    }
}""",
   "python": """from functools import lru_cache


class Solution:
    def isMatch(self, s, p):
        @lru_cache(maxsize=None)
        def dp(i, j):
            if j == len(p):
                return i == len(s)
            first = i < len(s) and p[j] in (s[i], ".")
            if j + 1 < len(p) and p[j + 1] == "*":
                return dp(i, j + 2) or (first and dp(i + 1, j))
            return first and dp(i + 1, j + 1)

        return dp(0, 0)""",
 },
 "wrong": {
   "note": "Treats \"x*\" as ONE or more copies of x, never zero — so \"c*a*b\" cannot match "
           "\"aab\".",
   "java": """class Solution {
    public boolean isMatch(String s, String p) {
        return go(s, p, 0, 0);
    }

    private boolean go(String s, String p, int i, int j) {
        if (j == p.length()) return i == s.length();
        boolean first = i < s.length() && (p.charAt(j) == s.charAt(i) || p.charAt(j) == '.');
        if (j + 1 < p.length() && p.charAt(j + 1) == '*')
            return first && (go(s, p, i + 1, j) || go(s, p, i + 1, j + 2));
        return first && go(s, p, i + 1, j + 1);
    }
}""",
 },
}


MISSIONS = [M_PATHS, M_LCS, M_COOLDOWN, M_COIN2, M_TARGET, M_INTERLEAVE, M_LIP, M_DISTINCT,
            M_EDIT, M_BURST, M_REGEX]

CINEMATIC = {
 "codename": "DIMENSIONAL COLLAPSE",
 "title": "End of Chapter Fourteen",
 "text": "The light-speed ship leaves from behind Jupiter with the fold forty hours away.\n\n"
         "It carries the archive, the seed bank's hull chart, the reconstructed logs, and "
         "eleven hundred people chosen by a filter nobody liked. Behind it the solar system "
         "lies down, planet by planet, into a painting the size of a galaxy — every ocean, "
         "every city, every face, spread one atom thick and perfectly preserved.\n\n"
         "Not everyone could leave. On the far moons, out past the fold's slowest edge, a "
         "few hundred thousand people watch it come and do the only arithmetic left to "
         "them: how much air, how much food, how many years.\n\n"
         "The numbers do not add up. They will have to decide, one allocation at a time, "
         "who gets what — and they will have to decide it without knowing what tomorrow "
         "will need. There is no time to search every possibility.\n\n"
         "There is only time to take the best choice in front of them, and never look back."
}

if __name__ == "__main__":
    apply(14, MISSIONS, cinematic=CINEMATIC)
