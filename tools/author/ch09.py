#!/usr/bin/env python3
"""Chapter 9 — THREE BODY SIMULATION, all 10 missions (Backtracking).

Every expected output comes from a backtracking helper that is first
cross-checked against an independent brute force (bitmasks, itertools
products and permutations, explicit-stack search) on random small inputs.
"""
import itertools
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(9)


# ----------------------------------------------------------- helpers

def canon_sets(rows):
    """Order-free inside and out: subsets, combinations."""
    return sorted(tuple(sorted(r)) for r in rows)


def canon_seqs(rows):
    """Order-free outside only: permutations, strings, partitions, boards."""
    return sorted(tuple(r) if isinstance(r, list) else r for r in rows)


def subsets(nums):
    out, path = [], []

    def go(i):
        out.append(path[:])
        for j in range(i, len(nums)):
            path.append(nums[j])
            go(j + 1)
            path.pop()
    go(0)
    return out


def subsets_brute(nums):
    n = len(nums)
    return [[nums[i] for i in range(n) if m >> i & 1] for m in range(1 << n)]


def combo_sum(cands, target):
    c, out, path = sorted(cands), [], []

    def go(i, rem):
        if rem == 0:
            out.append(path[:])
            return
        for j in range(i, len(c)):
            if c[j] > rem:
                break
            path.append(c[j])
            go(j, rem - c[j])
            path.pop()
    go(0, target)
    return out


def combo_sum_brute(cands, target):
    c = sorted(cands)
    return [list(t) for r in range(1, target // min(c) + 1)
            for t in itertools.combinations_with_replacement(c, r) if sum(t) == target]


def combo_sum2(cands, target):
    c, out, path = sorted(cands), [], []

    def go(i, rem):
        if rem == 0:
            out.append(path[:])
            return
        for j in range(i, len(c)):
            if j > i and c[j] == c[j - 1]:
                continue
            if c[j] > rem:
                break
            path.append(c[j])
            go(j + 1, rem - c[j])
            path.pop()
    go(0, target)
    return out


def combo_sum2_brute(cands, target):
    n = len(cands)
    got = {tuple(sorted(cands[i] for i in range(n) if m >> i & 1)) for m in range(1 << n)}
    return [list(t) for t in got if t and sum(t) == target]


def permute(nums):
    out, path, used = [], [], [False] * len(nums)

    def go():
        if len(path) == len(nums):
            out.append(path[:])
            return
        for i, v in enumerate(nums):
            if not used[i]:
                used[i] = True
                path.append(v)
                go()
                path.pop()
                used[i] = False
    go()
    return out


def subsets2(nums):
    a, out, path = sorted(nums), [], []

    def go(i):
        out.append(path[:])
        for j in range(i, len(a)):
            if j > i and a[j] == a[j - 1]:
                continue
            path.append(a[j])
            go(j + 1)
            path.pop()
    go(0)
    return out


def subsets2_brute(nums):
    return [list(t) for t in {tuple(sorted(s)) for s in subsets_brute(nums)}]


def parens(n):
    out = []

    def go(s, o, c):
        if len(s) == 2 * n:
            out.append(s)
            return
        if o < n:
            go(s + "(", o + 1, c)
        if c < o:
            go(s + ")", o, c + 1)
    go("", 0, 0)
    return out


def parens_brute(n):
    def ok(s):
        d = 0
        for ch in s:
            d += 1 if ch == "(" else -1
            if d < 0:
                return False
        return d == 0
    return ["".join(p) for p in itertools.product("()", repeat=2 * n) if ok(p)]


def exist(board, word):
    R, C = len(board), len(board[0])
    b = [row[:] for row in board]

    def dfs(r, c, i):
        if i == len(word):
            return True
        if r < 0 or c < 0 or r >= R or c >= C or b[r][c] != word[i]:
            return False
        b[r][c] = "#"
        ok = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1)
              or dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
        b[r][c] = word[i]
        return ok
    return any(dfs(r, c, 0) for r in range(R) for c in range(C))


def exist_brute(board, word):
    """Explicit stack of whole paths — no in-place marking to get wrong."""
    R, C = len(board), len(board[0])
    stack = [((r, c),) for r in range(R) for c in range(C) if board[r][c] == word[0]]
    while stack:
        path = stack.pop()
        if len(path) == len(word):
            return True
        r, c = path[-1]
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (0 <= nr < R and 0 <= nc < C and (nr, nc) not in path
                    and board[nr][nc] == word[len(path)]):
                stack.append(path + ((nr, nc),))
    return False


def partition(s):
    out, path = [], []

    def go(i):
        if i == len(s):
            out.append(path[:])
            return
        for j in range(i + 1, len(s) + 1):
            piece = s[i:j]
            if piece == piece[::-1]:
                path.append(piece)
                go(j)
                path.pop()
    go(0)
    return out


def partition_brute(s):
    n, out = len(s), []
    for m in range(1 << max(0, n - 1)):
        pieces, last = [], 0
        for k in range(1, n):
            if m >> (k - 1) & 1:
                pieces.append(s[last:k])
                last = k
        pieces.append(s[last:])
        if all(p == p[::-1] for p in pieces):
            out.append(pieces)
    return out


PHONE = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
         "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}


def letters(digits):
    if not digits:
        return []
    out = []

    def go(i, s):
        if i == len(digits):
            out.append(s)
            return
        for ch in PHONE[digits[i]]:
            go(i + 1, s + ch)
    go(0, "")
    return out


def letters_brute(digits):
    return ["".join(p) for p in itertools.product(*(PHONE[d] for d in digits))] if digits else []


def render(cols):
    n = len(cols)
    return ["." * c + "Q" + "." * (n - c - 1) for c in cols]


def queens(n):
    out, cols = [], []
    used_c, diag, anti = set(), set(), set()

    def go(r):
        if r == n:
            out.append(render(cols))
            return
        for c in range(n):
            if c in used_c or r - c in diag or r + c in anti:
                continue
            used_c.add(c); diag.add(r - c); anti.add(r + c); cols.append(c)
            go(r + 1)
            used_c.discard(c); diag.discard(r - c); anti.discard(r + c); cols.pop()
    go(0)
    return out


def queens_brute(n):
    return [render(p) for p in itertools.permutations(range(n))
            if len({r - c for r, c in enumerate(p)}) == n
            and len({r + c for r, c in enumerate(p)}) == n]


# ----------------------------------------------------------- cross-checks

def distinct(lo, hi, k):
    return rng.sample(range(lo, hi + 1), k)


for _ in range(300):
    nums = distinct(-10, 10, rng.randint(1, 8))
    assert canon_sets(subsets(nums)) == canon_sets(subsets_brute(nums))
    cands = distinct(2, 12, rng.randint(1, 6))
    tgt = rng.randint(1, 20)
    assert canon_sets(combo_sum(cands, tgt)) == canon_sets(combo_sum_brute(cands, tgt)), (cands, tgt)
    cands = [rng.randint(1, 6) for _ in range(rng.randint(1, 12))]
    tgt = rng.randint(1, 15)
    assert canon_sets(combo_sum2(cands, tgt)) == canon_sets(combo_sum2_brute(cands, tgt)), (cands, tgt)
    nums = distinct(-10, 10, rng.randint(1, 5))
    assert canon_seqs(permute(nums)) == canon_seqs(itertools.permutations(nums))
    assert len(permute(nums)) == len(set(map(tuple, permute(nums))))
    nums = [rng.randint(-2, 2) for _ in range(rng.randint(1, 9))]
    assert canon_sets(subsets2(nums)) == canon_sets(subsets2_brute(nums)), nums
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 10)))
    assert canon_seqs(partition(s)) == canon_seqs(partition_brute(s)), s
    d = "".join(rng.choice("23456789") for _ in range(rng.randint(0, 4)))
    assert canon_seqs(letters(d)) == canon_seqs(letters_brute(d))
for n in range(1, 7):
    assert canon_seqs(parens(n)) == canon_seqs(parens_brute(n))
for n in range(1, 9):
    assert canon_seqs(queens(n)) == canon_seqs(queens_brute(n))
assert [len(queens(n)) for n in range(1, 10)] == [1, 0, 0, 2, 10, 4, 40, 92, 352]


def walk_word(board, length):
    """A word that really is on the board: the letters of a random simple path."""
    R, C = len(board), len(board[0])
    for _ in range(50):
        r, c = rng.randrange(R), rng.randrange(C)
        path = [(r, c)]
        while len(path) < length:
            nxt = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= r + dr < R and 0 <= c + dc < C and (r + dr, c + dc) not in path]
            if not nxt:
                break
            r, c = rng.choice(nxt)
            path.append((r, c))
        if len(path) == length:
            return "".join(board[r][c] for r, c in path)
    return board[0][0]


def rand_board(R, C, alpha):
    return [[rng.choice(alpha) for _ in range(C)] for _ in range(R)]


for _ in range(400):
    b = rand_board(rng.randint(1, 4), rng.randint(1, 4), "ABC")
    w = (walk_word(b, rng.randint(1, 6)) if rng.random() < 0.5
         else "".join(rng.choice("ABC") for _ in range(rng.randint(1, 6))))
    assert exist(b, w) == exist_brute(b, w), (b, w)


# ----------------------------------------------------------- test builders

def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


def shuffled(a):
    a = list(a)
    rng.shuffle(a)
    return a


def combo_ok(cands, tgt):
    return len(combo_sum(cands, tgt)) < 150     # LeetCode's own guarantee


SUB_RAND = [distinct(-10, 10, k) for k in (4, 7, 8, 9)]
COMBO_RAND = []
while len(COMBO_RAND) < 5:
    c, tg = distinct(2, 40, rng.randint(2, 12)), rng.randint(8, 40)
    if combo_ok(c, tg) and combo_sum(c, tg):
        COMBO_RAND.append((c, tg))
COMBO2_MIX = shuffled([1] * 50 + [2] * 30 + [3] * 20)
COMBO2_RAND = [[rng.randint(1, 50) for _ in range(100)], [rng.randint(1, 10) for _ in range(40)],
               [rng.randint(1, 30) for _ in range(25)]]
PERM_RAND = [distinct(-10, 10, k) for k in (4, 5, 6)]
SUB2_RAND = [[rng.randint(-3, 3) for _ in range(10)], [rng.randint(0, 2) for _ in range(9)],
             [rng.randint(-10, 10) for _ in range(10)]]
WS_BOARD = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]]
WS_RAND = []
for R, C, alpha in ((6, 6, "ABCD"), (5, 6, "abcAB"), (6, 6, "AB"), (4, 5, "XYZ"), (6, 6, "ab")):
    b = rand_board(R, C, alpha)
    WS_RAND.append((b, walk_word(b, rng.randint(6, 15))))
    WS_RAND.append((b, "".join(rng.choice(alpha) for _ in range(rng.randint(5, 12)))))
WS_ALL_A = [["A"] * 6 for _ in range(6)]
PAL_RAND = ["".join(rng.choice("ab") for _ in range(14)), "".join(rng.choice("abc") for _ in range(16))]

assert all(len(set(x)) == len(x) for x in SUB_RAND + PERM_RAND + [c for c, _ in COMBO_RAND])
for b, w in WS_RAND:
    assert exist(b, w) == exist_brute(b, w)


MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "subsets",
 "limits": {"nums.length": [1, 10], "nums[i]": [-10, 10]},
 "story": {
   "title": "The Parameter Sweep",
   "brief": "<p>The director's question goes to the simulation floor: is there any orbit "
            "around three suns where water stays liquid long enough for something to grow?</p>"
            "<p>The orbital model has a list of correction terms — tidal drag, radiation "
            "pressure, relativistic precession, a dozen more — and nobody agrees which ones "
            "matter. So nobody gets to choose. The sweep runs the model once for <em>every "
            "combination</em> of terms switched on, including none at all, and lets the "
            "results decide.</p>",
   "directive": "Return every subset of a set of distinct integers.",
   "reward": "Every combination is queued. Most of the runs collapse within a simulated "
             "decade — but the ones that last all share the same three terms."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code> of <strong>unique</strong> "
                "elements, return all possible subsets (the power set).</p>"
                "<p>The solution set must not contain duplicate subsets. Return the subsets "
                "in any order; the order of elements inside a subset does not matter either.</p>",
   "examples": [
     {"input": "nums = [1,2,3]", "output": "[[],[1],[2],[1,2],[3],[1,3],[2,3],[1,2,3]]",
      "explain": None},
     {"input": "nums = [0]", "output": "[[],[0]]", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 10", "-10 <= nums[i] <= 10",
                   "all the numbers of nums are unique"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> subsets(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def subsets(self, nums: List[int]) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "subsets", "args": ["nums"],
           "arg_types": {"nums": "int[]"}, "compare": "unordered_deep",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"nums": v}, subsets(v), vis) for v, vis in [
     ([1, 2, 3], True), ([0], True), ([5, -3], False), ([-10, 10], False),
     *[(v, False) for v in SUB_RAND],
     (list(range(-1, 9)), False), (list(range(-10, 0)), False),
 ]],
 "hints": [
   "Every element is either in a subset or not — n yes/no decisions, so 2^n subsets. "
   "You need a systematic way to walk all of them without repeating one.",
   "Build subsets one element at a time. If the next element you add must come from "
   "<em>after</em> the last one you added, each subset gets built in exactly one order, "
   "so none repeats.",
   "Recurse with a start index: record a copy of the current path, then for i from start "
   "to n−1 add nums[i], recurse with start i+1, and remove it. In Java, add "
   "<code>new ArrayList&lt;&gt;(path)</code> — adding <code>path</code> itself stores one "
   "list that is empty by the end. O(n · 2^n).",
 ],
 "complexity": {"time": "O(n · 2^n)", "space": "O(n) besides the output"},
 "viz": "backtrack-tree", "viz_input": {"mode": "subsets", "nums": [1, 2, 3]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> subsets(int[] nums) {
        List<List<Integer>> res = new ArrayList<>();
        build(nums, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
        res.add(new ArrayList<>(path));
        for (int i = start; i < nums.length; i++) {
            path.add(nums[i]);
            build(nums, i + 1, path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
   "python": """class Solution:
    def subsets(self, nums):
        res, path = [], []

        def build(start):
            res.append(path[:])
            for i in range(start, len(nums)):
                path.append(nums[i])
                build(i + 1)
                path.pop()

        build(0)
        return res""",
 },
 "wrong": {
   "note": "Adds the shared path list instead of a copy, so every recorded subset is the "
           "same list — empty by the time the search finishes.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> subsets(int[] nums) {
        List<List<Integer>> res = new ArrayList<>();
        build(nums, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
        res.add(path);
        for (int i = start; i < nums.length; i++) {
            path.add(nums[i]);
            build(nums, i + 1, path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "combination-sum",
 "limits": {"candidates.length": [1, 30], "candidates[i]": [2, 40], "target": [1, 40]},
 "story": {
   "title": "Burn Plans",
   "brief": "<p>To test an orbit you have to reach it. The survey probe has a handful of "
            "thruster settings, each delivering a fixed impulse, and each can be fired as "
            "many times as you like.</p>"
            "<p>Flight dynamics wants every distinct way to deliver an exact total change in "
            "velocity — not the order of the burns, which the autopilot chooses, just which "
            "settings and how many times. Two plans that fire the same burns in a different "
            "order are the same plan.</p>",
   "directive": "Return every unique combination of candidates (reusable) that sums to target.",
   "reward": "The plans are filed. The cheapest one is a single long burn — and it points "
             "the probe at an orbit the sweep had already flagged."
 },
 "spec": {
   "statement": "<p>Given an array of <strong>distinct</strong> integers "
                "<code>candidates</code> and a target integer <code>target</code>, return a "
                "list of all <strong>unique combinations</strong> of <code>candidates</code> "
                "where the chosen numbers sum to <code>target</code>. You may return the "
                "combinations in any order.</p>"
                "<p>The <strong>same</strong> number may be chosen from "
                "<code>candidates</code> an <strong>unlimited number of times</strong>. Two "
                "combinations are unique if the frequency of at least one of the chosen "
                "numbers is different.</p>"
                "<p>The test cases guarantee fewer than 150 unique combinations.</p>",
   "examples": [
     {"input": "candidates = [2,3,6,7], target = 7", "output": "[[2,2,3],[7]]",
      "explain": "2 + 2 + 3 = 7 (2 used twice), and 7 = 7. These are the only two."},
     {"input": "candidates = [2,3,5], target = 8", "output": "[[2,2,2,2],[2,3,3],[3,5]]",
      "explain": None},
     {"input": "candidates = [2], target = 1", "output": "[]", "explain": None},
   ],
   "constraints": ["1 <= candidates.length <= 30", "2 <= candidates[i] <= 40",
                   "all elements of candidates are distinct", "1 <= target <= 40"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> combinationSum(int[] candidates, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "combinationSum", "args": ["candidates", "target"],
           "arg_types": {"candidates": "int[]", "target": "int"}, "compare": "unordered_deep",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"candidates": c, "target": tg}, combo_sum(c, tg), vis) for c, tg, vis in [
     ([2, 3, 6, 7], 7, True), ([2, 3, 5], 8, True), ([2], 1, True),
     ([7, 3, 2], 18, False), ([8, 7, 4, 3], 11, False), ([40], 40, False),
     ([2, 4, 6, 8], 40, False), ([39, 40], 1, False), ([5, 3], 4, False),
     (list(range(40, 10, -1)), 40, False),
     *[(c, tg, False) for c, tg in COMBO_RAND],
 ]],
 "hints": [
   "This is Subsets with two changes: an element may be picked again, and a path is only "
   "recorded when its sum hits the target exactly.",
   "To avoid [2,3] and [3,2] both appearing, never pick a candidate that comes "
   "<em>before</em> the one you just picked. To allow reuse, the next level may start at "
   "the <em>same</em> index.",
   "Sort the candidates. Recurse with (start, remaining): if remaining is 0, record a copy; "
   "otherwise for i from start, stop as soon as candidates[i] > remaining (everything after "
   "is larger), else add it and recurse with (i, remaining − candidates[i]).",
 ],
 "complexity": {"time": "O(N^(T/M + 1)) worst case — N candidates, target T, smallest M",
                "space": "O(T/M) recursion depth"},
 "viz": "backtrack-tree", "viz_input": {"mode": "combo", "nums": [2, 3, 6, 7], "target": 7},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> res = new ArrayList<>();
        build(candidates, 0, target, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] c, int start, int remaining, List<Integer> path,
                       List<List<Integer>> res) {
        if (remaining == 0) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = start; i < c.length && c[i] <= remaining; i++) {
            path.add(c[i]);
            build(c, i, remaining - c[i], path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
   "python": """class Solution:
    def combinationSum(self, candidates, target):
        c = sorted(candidates)
        res, path = [], []

        def build(start, remaining):
            if remaining == 0:
                res.append(path[:])
                return
            for i in range(start, len(c)):
                if c[i] > remaining:
                    break
                path.append(c[i])
                build(i, remaining - c[i])
                path.pop()

        build(0, target)
        return res""",
 },
 "wrong": {
   "note": "Restarts every level at index 0, so the same combination is produced once per "
           "ordering — [2,2,3], [2,3,2] and [3,2,2] all appear.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> res = new ArrayList<>();
        build(candidates, target, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] c, int remaining, List<Integer> path, List<List<Integer>> res) {
        if (remaining == 0) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = 0; i < c.length && c[i] <= remaining; i++) {
            path.add(c[i]);
            build(c, remaining - c[i], path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "combination-sum-ii",
 "limits": {"candidates.length": [1, 100], "candidates[i]": [1, 50], "target": [1, 30]},
 "story": {
   "title": "Spent Charges",
   "brief": "<p>The thrusters are not infinite after all. The probe carries a salvaged rack "
            "of single-use charges, each with a fixed yield — and the rack came from a "
            "factory, so many charges share the same yield.</p>"
            "<p>Each charge fires once. Flight dynamics again wants every distinct plan that "
            "hits the exact impulse. Two plans that use different physical charges of the "
            "same yields are the same plan, and listing it twice wastes a review slot.</p>",
   "directive": "Return every unique combination (each element used at most once) summing to target.",
   "reward": "Ninety-one plans, none repeated. The rack has exactly enough charges for one "
             "approach and one correction — no more."
 },
 "spec": {
   "statement": "<p>Given a collection of candidate numbers <code>candidates</code> (which "
                "may contain duplicates) and a target number <code>target</code>, find all "
                "unique combinations in <code>candidates</code> where the numbers sum to "
                "<code>target</code>.</p>"
                "<p>Each number in <code>candidates</code> may be used <strong>once</strong> "
                "in a combination. The solution set must not contain duplicate "
                "combinations; return them in any order.</p>",
   "examples": [
     {"input": "candidates = [10,1,2,7,6,1,5], target = 8",
      "output": "[[1,1,6],[1,2,5],[1,7],[2,6]]", "explain": None},
     {"input": "candidates = [2,5,2,1,2], target = 5", "output": "[[1,2,2],[5]]",
      "explain": "Three 2s, but [1,2,2] is listed once."},
   ],
   "constraints": ["1 <= candidates.length <= 100", "1 <= candidates[i] <= 50",
                   "1 <= target <= 30"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> combinationSum2(int[] candidates, int target) {\n        \n    }\n}",
   "python": "class Solution:\n    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "combinationSum2", "args": ["candidates", "target"],
           "arg_types": {"candidates": "int[]", "target": "int"}, "compare": "unordered_deep",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"candidates": c, "target": tg}, combo_sum2(c, tg), vis) for c, tg, vis in [
     ([10, 1, 2, 7, 6, 1, 5], 8, True), ([2, 5, 2, 1, 2], 5, True),
     ([1], 1, False), ([2], 1, False), ([1, 1, 1, 2, 2], 3, False),
     ([3, 1, 3, 5, 1, 1], 8, False), ([50, 50, 50], 30, False),
     ([1] * 100, 30, False), (COMBO2_MIX, 30, False),
     *[(c, 30, False) for c in COMBO2_RAND],
 ]],
 "hints": [
   "Each element can be used once, so the next level starts one index later — but that "
   "alone still lists [1,7] twice when there are two 1s.",
   "Sort first, so equal values sit side by side. Where exactly does the duplicate come "
   "from? From trying two equal values <em>at the same level</em> of the search.",
   "In the loop over i from start: skip candidates[i] when i > start and it equals "
   "candidates[i−1]. Going deeper with an equal value is still allowed (that is how "
   "[1,1,6] is built). Collecting into a Set and deduplicating afterwards gets the right "
   "answer, but explores every duplicate first — with a hundred 1s, that never finishes.",
 ],
 "complexity": {"time": "O(2^n) worst case", "space": "O(n) recursion depth"},
 "viz": "backtrack-tree", "viz_input": {"mode": "combo2", "nums": [2, 5, 2, 1, 2], "target": 5},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum2(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> res = new ArrayList<>();
        build(candidates, 0, target, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] c, int start, int remaining, List<Integer> path,
                       List<List<Integer>> res) {
        if (remaining == 0) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = start; i < c.length && c[i] <= remaining; i++) {
            if (i > start && c[i] == c[i - 1]) continue;
            path.add(c[i]);
            build(c, i + 1, remaining - c[i], path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
   "python": """class Solution:
    def combinationSum2(self, candidates, target):
        c = sorted(candidates)
        res, path = [], []

        def build(start, remaining):
            if remaining == 0:
                res.append(path[:])
                return
            for i in range(start, len(c)):
                if c[i] > remaining:
                    break
                if i > start and c[i] == c[i - 1]:
                    continue
                path.append(c[i])
                build(i + 1, remaining - c[i])
                path.pop()

        build(0, target)
        return res""",
 },
 "wrong": {
   "note": "Never skips equal siblings, so [1,7] appears once per copy of 1.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum2(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> res = new ArrayList<>();
        build(candidates, 0, target, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] c, int start, int remaining, List<Integer> path,
                       List<List<Integer>> res) {
        if (remaining == 0) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = start; i < c.length && c[i] <= remaining; i++) {
            path.add(c[i]);
            build(c, i + 1, remaining - c[i], path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
 },
 "slow": {
   "note": "Correct, but explores every duplicate combination and removes repeats with a "
           "HashSet afterwards — exponential in the number of equal values.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum2(int[] candidates, int target) {
        Arrays.sort(candidates);
        Set<List<Integer>> seen = new HashSet<>();
        build(candidates, 0, target, new ArrayList<>(), seen);
        return new ArrayList<>(seen);
    }

    private void build(int[] c, int start, int remaining, List<Integer> path,
                       Set<List<Integer>> seen) {
        if (remaining == 0) {
            seen.add(new ArrayList<>(path));
            return;
        }
        for (int i = start; i < c.length && c[i] <= remaining; i++) {
            path.add(c[i]);
            build(c, i + 1, remaining - c[i], path, seen);
            path.remove(path.size() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "permutations",
 "limits": {"nums.length": [1, 6], "nums[i]": [-10, 10]},
 "story": {
   "title": "Sunrise Orders",
   "brief": "<p>On a planet with three suns, a day does not have one sunrise. It has as many "
            "as there are suns, in whatever order the orbits deliver them — and the order "
            "decides whether the day is survivable.</p>"
            "<p>The climate model needs every possible rising order for the bodies in the "
            "sky, so each can be matched against the probe's surface logs. Here order is "
            "everything: the same suns in a different sequence are a different day.</p>",
   "directive": "Return every permutation of an array of distinct integers.",
   "reward": "Every order is matched against the logs. Only one appears more than twice in "
             "a row — the order that comes before a Stable Era."
 },
 "spec": {
   "statement": "<p>Given an array <code>nums</code> of <strong>distinct</strong> integers, "
                "return all the possible permutations. You can return the answer in any "
                "order (the order of the permutations, not of the elements inside one).</p>",
   "examples": [
     {"input": "nums = [1,2,3]", "output": "[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]",
      "explain": None},
     {"input": "nums = [0,1]", "output": "[[0,1],[1,0]]", "explain": None},
     {"input": "nums = [1]", "output": "[[1]]", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 6", "-10 <= nums[i] <= 10",
                   "all the integers of nums are unique"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> permute(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def permute(self, nums: List[int]) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "permute", "args": ["nums"],
           "arg_types": {"nums": "int[]"}, "compare": "unordered",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"nums": v}, permute(v), vis) for v, vis in [
     ([1, 2, 3], True), ([0, 1], True), ([1], True), ([-10, 10], False),
     ([4, -2, 7, 1], False), *[(v, False) for v in PERM_RAND],
     ([-10, 10, 0, 5, -5, 3], False),
 ]],
 "hints": [
   "Unlike Subsets, a later level may pick an element that comes <em>before</em> the last "
   "one — [2,1] and [1,2] are different answers. What is the only thing that rules a "
   "choice out?",
   "An element already on the path. Track which indices are in use with a boolean array, "
   "and the path is complete when its length is n.",
   "For each unused i: mark it, append nums[i], recurse, then pop and unmark. The undo step "
   "is what lets the next sibling use that element. (Swapping in place also works — but "
   "only if you swap back.) O(n · n!).",
 ],
 "complexity": {"time": "O(n · n!)", "space": "O(n) besides the output"},
 "viz": "backtrack-tree", "viz_input": {"mode": "perm", "nums": [1, 2, 3]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> permute(int[] nums) {
        List<List<Integer>> res = new ArrayList<>();
        build(nums, new boolean[nums.length], new ArrayList<>(), res);
        return res;
    }

    private void build(int[] nums, boolean[] used, List<Integer> path, List<List<Integer>> res) {
        if (path.size() == nums.length) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = 0; i < nums.length; i++) {
            if (used[i]) continue;
            used[i] = true;
            path.add(nums[i]);
            build(nums, used, path, res);
            path.remove(path.size() - 1);
            used[i] = false;
        }
    }
}""",
   "python": """class Solution:
    def permute(self, nums):
        res, path, used = [], [], [False] * len(nums)

        def build():
            if len(path) == len(nums):
                res.append(path[:])
                return
            for i in range(len(nums)):
                if used[i]:
                    continue
                used[i] = True
                path.append(nums[i])
                build()
                path.pop()
                used[i] = False

        build()
        return res""",
 },
 "wrong": {
   "note": "Swaps elements into place but never swaps them back, so later branches start "
           "from a scrambled array: some permutations repeat and others never appear.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> permute(int[] nums) {
        List<List<Integer>> res = new ArrayList<>();
        build(nums, 0, res);
        return res;
    }

    private void build(int[] a, int k, List<List<Integer>> res) {
        if (k == a.length) {
            List<Integer> p = new ArrayList<>();
            for (int v : a) p.add(v);
            res.add(p);
            return;
        }
        for (int i = k; i < a.length; i++) {
            int t = a[k]; a[k] = a[i]; a[i] = t;
            build(a, k + 1, res);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "subsets-ii",
 "limits": {"nums.length": [1, 10], "nums[i]": [-10, 10]},
 "story": {
   "title": "Twin Receivers",
   "brief": "<p>The probe's surface lander carries a bank of receivers. Some are identical "
            "units from the same batch — same band, same gain, indistinguishable in the "
            "data.</p>"
            "<p>Mission control wants to plan every distinct listening configuration: which "
            "receivers are on. Two configurations that differ only in <em>which</em> of two "
            "identical units is switched on produce the same data, so they count once.</p>",
   "directive": "Return every distinct subset of an array that may contain duplicates.",
   "reward": "Each configuration listened once. One of them picks up a carrier wave from "
             "the planet's night side."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code> that may contain duplicates, "
                "return all possible subsets (the power set).</p>"
                "<p>The solution set must not contain duplicate subsets — two subsets with "
                "the same elements, in any order, are the same. Return them in any order.</p>",
   "examples": [
     {"input": "nums = [1,2,2]", "output": "[[],[1],[1,2],[1,2,2],[2],[2,2]]",
      "explain": None},
     {"input": "nums = [0]", "output": "[[],[0]]", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 10", "-10 <= nums[i] <= 10"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> subsetsWithDup(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "subsetsWithDup", "args": ["nums"],
           "arg_types": {"nums": "int[]"}, "compare": "unordered_deep",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"nums": v}, subsets2(v), vis) for v, vis in [
     ([1, 2, 2], True), ([0], True), ([4, 4, 4, 1, 4], False), ([1] * 10, False),
     ([2, 1, 2, 1, 3], False), ([-1, 1, 2, -1, 2, 1, 0, 0, 3, 3], False),
     *[(v, False) for v in SUB2_RAND], (list(range(1, 11)), False),
 ]],
 "hints": [
   "Start from Subsets. With [1,2,2], plain Subsets builds [2] twice — once with each 2. "
   "Sorting puts equal values next to each other; now where do the repeats come from?",
   "From trying two equal values as alternatives <em>at the same level</em>. Choosing the "
   "second 2 after the first one (going deeper) is fine — that is [2,2].",
   "Sort, then in the loop over i from start skip nums[i] when i > start and nums[i] == "
   "nums[i−1]. It must be i > start, not i > 0: i > 0 would also block going deeper and "
   "lose [2,2].",
 ],
 "complexity": {"time": "O(n · 2^n)", "space": "O(n) besides the output"},
 "viz": "backtrack-tree", "viz_input": {"mode": "subsets2", "nums": [1, 2, 2]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> subsetsWithDup(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> res = new ArrayList<>();
        build(nums, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
        res.add(new ArrayList<>(path));
        for (int i = start; i < nums.length; i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;
            path.add(nums[i]);
            build(nums, i + 1, path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
   "python": """class Solution:
    def subsetsWithDup(self, nums):
        a = sorted(nums)
        res, path = [], []

        def build(start):
            res.append(path[:])
            for i in range(start, len(a)):
                if i > start and a[i] == a[i - 1]:
                    continue
                path.append(a[i])
                build(i + 1)
                path.pop()

        build(0)
        return res""",
 },
 "wrong": {
   "note": "Skips a value whenever it equals the previous index (i > 0), which also blocks "
           "going deeper — [2,2] and [1,2,2] are never built.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> subsetsWithDup(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> res = new ArrayList<>();
        build(nums, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
        res.add(new ArrayList<>(path));
        for (int i = start; i < nums.length; i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue;
            path.add(nums[i]);
            build(nums, i + 1, path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 6
{
 "id": "generate-parentheses",
 "limits": {"n": [1, 8]},
 "story": {
   "title": "Stable and Chaotic Eras",
   "brief": "<p>The carrier wave is a calendar. The civilisation on the night side counts "
            "its history in eras: a Stable Era opens when the suns settle and must close "
            "before the next one can — but a Chaotic Era can nest whole Stable Eras inside "
            "it.</p>"
            "<p>To read the calendar, the linguists need every well-formed history with "
            "<em>n</em> eras: every way to open and close n eras so that none closes before "
            "it opened. An era is a pair of brackets; a history is a balanced string.</p>",
   "directive": "Generate every well-formed string of n pairs of parentheses.",
   "reward": "The calendar parses. Their history has had more than two hundred eras. Fewer "
             "than ten were stable for longer than a generation."
 },
 "spec": {
   "statement": "<p>Given <code>n</code> pairs of parentheses, write a function to generate "
                "all combinations of well-formed parentheses. Return them in any order.</p>",
   "examples": [
     {"input": "n = 3", "output": '["((()))","(()())","(())()","()(())","()()()"]',
      "explain": None},
     {"input": "n = 1", "output": '["()"]', "explain": None},
   ],
   "constraints": ["1 <= n <= 8"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<String> generateParenthesis(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def generateParenthesis(self, n: int) -> List[str]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "generateParenthesis", "args": ["n"],
           "arg_types": {"n": "int"}, "compare": "unordered",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"n": n}, parens(n), n in (3, 1)) for n in [3, 1, 2, 4, 5, 6, 7, 8]],
 "hints": [
   "Generating all 2^(2n) strings and filtering the valid ones works for small n, but "
   "almost all of them are invalid. Can you avoid ever building an invalid prefix?",
   "Track how many '(' and ')' you have placed. When is a '(' legal? When is a ')' legal?",
   "'(' is legal while open < n; ')' is legal only while close < open (there is something "
   "to close). Recurse on both options; when the length reaches 2n the string is complete "
   "and balanced by construction. The count is the nth Catalan number.",
 ],
 "complexity": {"time": "O(4^n / √n)", "space": "O(n) recursion depth"},
 "viz": "backtrack-tree", "viz_input": {"mode": "parens", "n": 3},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<String> generateParenthesis(int n) {
        List<String> res = new ArrayList<>();
        build(n, 0, 0, new StringBuilder(), res);
        return res;
    }

    private void build(int n, int open, int close, StringBuilder sb, List<String> res) {
        if (sb.length() == 2 * n) {
            res.add(sb.toString());
            return;
        }
        if (open < n) {
            sb.append('(');
            build(n, open + 1, close, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
        if (close < open) {
            sb.append(')');
            build(n, open, close + 1, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
    }
}""",
   "python": """class Solution:
    def generateParenthesis(self, n):
        res, path = [], []

        def build(open_, close):
            if len(path) == 2 * n:
                res.append("".join(path))
                return
            if open_ < n:
                path.append("(")
                build(open_ + 1, close)
                path.pop()
            if close < open_:
                path.append(")")
                build(open_, close + 1)
                path.pop()

        build(0, 0)
        return res""",
 },
 "wrong": {
   "note": "Allows ')' whenever fewer than n have been placed (close < n) instead of only "
           "while one is open, so strings like \"())(\" slip through.",
   "java": """import java.util.*;

class Solution {
    public List<String> generateParenthesis(int n) {
        List<String> res = new ArrayList<>();
        build(n, 0, 0, new StringBuilder(), res);
        return res;
    }

    private void build(int n, int open, int close, StringBuilder sb, List<String> res) {
        if (sb.length() == 2 * n) {
            res.add(sb.toString());
            return;
        }
        if (open < n) {
            sb.append('(');
            build(n, open + 1, close, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
        if (close < n) {
            sb.append(')');
            build(n, open, close + 1, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 7
{
 "id": "word-search",
 "limits": {"board.length": [1, 6], "word.length": [1, 15]},
 "story": {
   "title": "Hull Inscription",
   "brief": "<p>The seed bank's hull is not smooth. Close imaging shows a lattice of glyphs "
            "etched into it, row on row — and the back channel has started naming words, "
            "as if asking whether we can find them.</p>"
            "<p>A word is on the hull if you can trace it through glyphs that touch "
            "horizontally or vertically, never using the same glyph twice in one tracing. "
            "Each named word needs a yes or a no before the channel sends the next.</p>",
   "directive": "Decide whether a word can be traced through adjacent cells of a grid.",
   "reward": "Yes. The word was traceable — and the path it traces on the hull is the "
             "shape of the three suns' orbit."
 },
 "spec": {
   "statement": "<p>Given an <code>m x n</code> grid of characters <code>board</code> and a "
                "string <code>word</code>, return <code>true</code> if <code>word</code> "
                "exists in the grid.</p>"
                "<p>The word can be constructed from letters of sequentially adjacent cells, "
                "where adjacent cells are horizontally or vertically neighbouring. The same "
                "letter cell may not be used more than once. Letters are case-sensitive.</p>",
   "examples": [
     {"input": 'board = [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], word = "ABCCED"',
      "output": "true", "explain": None},
     {"input": 'board = [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], word = "SEE"',
      "output": "true", "explain": None},
     {"input": 'board = [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], word = "ABCB"',
      "output": "false", "explain": "The path would need to reuse the B."},
   ],
   "constraints": ["m == board.length", "n == board[i].length", "1 <= m, n <= 6",
                   "1 <= word.length <= 15",
                   "board and word consist of only lowercase and uppercase English letters"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public boolean exist(char[][] board, String word) {\n        \n    }\n}",
   "python": "class Solution:\n    def exist(self, board: List[List[str]], word: str) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "exist", "args": ["board", "word"],
           "arg_types": {"board": "char[][]", "word": "string"}, "compare": "exact",
           "timeout": {"java": 8, "python": 15}},
 "tests": [t({"board": b, "word": w}, exist(b, w), vis) for b, w, vis in [
     (WS_BOARD, "ABCCED", True), (WS_BOARD, "SEE", True), (WS_BOARD, "ABCB", True),
     ([["a"]], "a", False), ([["a"]], "b", False), ([["A", "B"]], "ABA", False),
     ([["a", "a"]], "aaa", False), ([["a", "b"], ["c", "d"]], "abcd", False),
     ([["a", "b"], ["c", "d"]], "acdb", False), ([["a", "A"]], "aA", False),
     ([["a", "A"]], "AA", False), ([["C", "A", "A"], ["A", "A", "A"], ["B", "C", "D"]], "AAB", False),
     (WS_BOARD, "ESEECCBA", False), (WS_BOARD, "ABCESEEDASFC", False),
     *[(b, w, False) for b, w in WS_RAND],
     (WS_ALL_A, "A" * 15, False), (WS_ALL_A, "A" * 14 + "B", False),
 ]],
 "hints": [
   "Any cell could be where the word starts. From a start, the word continues into one of "
   "four neighbours — and from there, into one of <em>its</em> neighbours. That is a "
   "search tree.",
   "DFS from every cell with an index into the word. Fail immediately on out-of-bounds or "
   "a wrong letter. The hard part is 'never reuse a cell': you need to know what is on the "
   "current path, and forget it when you back out.",
   "Mark the cell before recursing (overwrite it with '#'), try the four neighbours with "
   "index+1, then restore the letter. Return true when the index reaches word.length(). "
   "O(m·n·3^L). Follow-up pruning: if the board lacks enough of some letter, answer false "
   "before searching at all.",
 ],
 "complexity": {"time": "O(m · n · 3^L)", "space": "O(L) recursion depth"},
 "viz": "backtrack-tree",
 "viz_input": {"mode": "word", "board": WS_BOARD, "word": "ABCCED"},
 "reference": {
   "java": """class Solution {
    public boolean exist(char[][] board, String word) {
        for (int r = 0; r < board.length; r++)
            for (int c = 0; c < board[0].length; c++)
                if (dfs(board, word, r, c, 0)) return true;
        return false;
    }

    private boolean dfs(char[][] b, String w, int r, int c, int i) {
        if (i == w.length()) return true;
        if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i))
            return false;
        char keep = b[r][c];
        b[r][c] = '#';
        boolean found = dfs(b, w, r + 1, c, i + 1) || dfs(b, w, r - 1, c, i + 1)
                     || dfs(b, w, r, c + 1, i + 1) || dfs(b, w, r, c - 1, i + 1);
        b[r][c] = keep;
        return found;
    }
}""",
   "python": """class Solution:
    def exist(self, board, word):
        R, C = len(board), len(board[0])

        def dfs(r, c, i):
            if i == len(word):
                return True
            if r < 0 or c < 0 or r >= R or c >= C or board[r][c] != word[i]:
                return False
            keep, board[r][c] = board[r][c], "#"
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1)
                     or dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
            board[r][c] = keep
            return found

        return any(dfs(r, c, 0) for r in range(R) for c in range(C))""",
 },
 "wrong": {
   "note": "Never marks visited cells, so a path may step back onto a cell it already used "
           "— \"ABA\" is found on a board that holds one A.",
   "java": """class Solution {
    public boolean exist(char[][] board, String word) {
        for (int r = 0; r < board.length; r++)
            for (int c = 0; c < board[0].length; c++)
                if (dfs(board, word, r, c, 0)) return true;
        return false;
    }

    private boolean dfs(char[][] b, String w, int r, int c, int i) {
        if (i == w.length()) return true;
        if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i))
            return false;
        return dfs(b, w, r + 1, c, i + 1) || dfs(b, w, r - 1, c, i + 1)
            || dfs(b, w, r, c + 1, i + 1) || dfs(b, w, r, c - 1, i + 1);
    }
}""",
 },
},

# ------------------------------------------------------------------ 8
{
 "id": "palindrome-partitioning",
 "limits": {"s.length": [1, 16]},
 "story": {
   "title": "Mirrored Pulses",
   "brief": "<p>The back channel's replies arrive as one unbroken pulse train. The "
            "linguists have one solid finding: every unit of meaning in the Trisolaran "
            "framing is a palindrome — it reads the same forwards and backwards, so it "
            "survives being received in either direction.</p>"
            "<p>Nobody knows where one unit ends and the next begins. So the decoder wants "
            "every way to cut the train into consecutive pieces that are all palindromes, "
            "and the linguists will rank them.</p>",
   "directive": "Return every way to partition a string into palindromic substrings.",
   "reward": "The decoder ranks the partitions. The most likely one splits the latest reply "
             "into four words, and the second word repeats in every reply since 1971."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code>, partition <code>s</code> such that every "
                "substring of the partition is a <strong>palindrome</strong>. Return all "
                "possible palindrome partitionings of <code>s</code>, in any order (the "
                "pieces inside one partition stay in string order).</p>",
   "examples": [
     {"input": 's = "aab"', "output": '[["a","a","b"],["aa","b"]]', "explain": None},
     {"input": 's = "a"', "output": '[["a"]]', "explain": None},
   ],
   "constraints": ["1 <= s.length <= 16", "s contains only lowercase English letters"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<String>> partition(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def partition(self, s: str) -> List[List[str]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "partition", "args": ["s"],
           "arg_types": {"s": "string"}, "compare": "unordered",
           "timeout": {"java": 8, "python": 10}},
 "tests": [t({"s": s}, partition(s), vis) for s, vis in [
     ("aab", True), ("a", True), ("ab", False), ("aba", False), ("abca", False),
     ("racecar", False), ("abbaabba", False), ("noonabbad", False), ("abcdefghijklmnop", False),
     ("a" * 12, False), *[(s, False) for s in PAL_RAND],
 ]],
 "hints": [
   "The first piece of any partition is a prefix of s. Which prefixes are allowed to be "
   "the first piece?",
   "Only palindromic ones. After cutting one off, the rest of the string is the same "
   "problem again — so recurse on the remainder, starting at the cut.",
   "build(start): if start == n, record a copy of the pieces. Otherwise for every end from "
   "start to n−1, if s[start..end] is a palindrome, add it, recurse on end+1, and remove "
   "it. Check palindromes with two pointers (or precompute an n×n table). O(n · 2^n).",
 ],
 "complexity": {"time": "O(n · 2^n)", "space": "O(n) besides the output"},
 "viz": "backtrack-tree", "viz_input": {"mode": "partition", "s": "aab"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<String>> partition(String s) {
        List<List<String>> res = new ArrayList<>();
        build(s, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(String s, int start, List<String> path, List<List<String>> res) {
        if (start == s.length()) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int end = start; end < s.length(); end++) {
            if (!isPalindrome(s, start, end)) continue;
            path.add(s.substring(start, end + 1));
            build(s, end + 1, path, res);
            path.remove(path.size() - 1);
        }
    }

    private boolean isPalindrome(String s, int i, int j) {
        while (i < j) if (s.charAt(i++) != s.charAt(j--)) return false;
        return true;
    }
}""",
   "python": """class Solution:
    def partition(self, s):
        res, path = [], []

        def build(start):
            if start == len(s):
                res.append(path[:])
                return
            for end in range(start + 1, len(s) + 1):
                piece = s[start:end]
                if piece == piece[::-1]:
                    path.append(piece)
                    build(end)
                    path.pop()

        build(0)
        return res""",
 },
 "wrong": {
   "note": "Calls a piece a palindrome when its first and last letters match, without "
           "checking the middle — \"abca\" is accepted as one piece.",
   "java": """import java.util.*;

class Solution {
    public List<List<String>> partition(String s) {
        List<List<String>> res = new ArrayList<>();
        build(s, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(String s, int start, List<String> path, List<List<String>> res) {
        if (start == s.length()) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int end = start; end < s.length(); end++) {
            if (s.charAt(start) != s.charAt(end)) continue;
            path.add(s.substring(start, end + 1));
            build(s, end + 1, path, res);
            path.remove(path.size() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 9
{
 "id": "letter-combinations-of-a-phone-number",
 "limits": {"digits.length": [0, 4]},
 "story": {
   "title": "The 1971 Keypad",
   "brief": "<p>The oldest traffic on the back channel predates the network it runs on. In "
            "1971 it travelled over a telephone exchange, as digits — and each digit on that "
            "keypad stood for three or four letters.</p>"
            "<p>The archive holds the digit strings but not the letters. To recover the "
            "words, the analysts need every letter string a digit string could have "
            "meant: one letter per digit, in order.</p>",
   "directive": "Return every letter combination a string of phone digits could represent.",
   "reward": "Most candidates are noise. One is a name — the same one that sat at the top "
             "of the deterrence schedule."
 },
 "spec": {
   "statement": "<p>Given a string containing digits from <code>2-9</code> inclusive, "
                "return all possible letter combinations that the number could represent, "
                "in any order. The mapping is the telephone keypad: 2 → abc, 3 → def, "
                "4 → ghi, 5 → jkl, 6 → mno, 7 → pqrs, 8 → tuv, 9 → wxyz.</p>"
                "<p>An empty input has no combinations: return an empty list.</p>",
   "examples": [
     {"input": 'digits = "23"', "output": '["ad","ae","af","bd","be","bf","cd","ce","cf"]',
      "explain": None},
     {"input": 'digits = ""', "output": "[]", "explain": None},
     {"input": 'digits = "2"', "output": '["a","b","c"]', "explain": None},
   ],
   "constraints": ["0 <= digits.length <= 4", "digits[i] is a digit in the range ['2', '9']"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<String> letterCombinations(String digits) {\n        \n    }\n}",
   "python": "class Solution:\n    def letterCombinations(self, digits: str) -> List[str]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "letterCombinations", "args": ["digits"],
           "arg_types": {"digits": "string"}, "compare": "unordered",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"digits": d}, letters(d), vis) for d, vis in [
     ("23", True), ("", True), ("2", True), ("7", False), ("9", False), ("79", False),
     ("22", False), ("234", False), ("2345", False), ("6789", False), ("9999", False),
     ("7777", False),
 ]],
 "hints": [
   "With a known number of digits you could write that many nested loops — but the "
   "number of digits varies. Recursion gives you one 'loop' per level.",
   "Level i chooses a letter for digit i. When i reaches the end, the letters chosen so far "
   "are one combination.",
   "Keep a keypad table, recurse with (index, StringBuilder): at the end record the string; "
   "otherwise for each letter of digit[index] append, recurse, delete. Return an empty list "
   "for empty input — not a list holding the empty string. O(4^n · n).",
 ],
 "complexity": {"time": "O(n · 4^n)", "space": "O(n) besides the output"},
 "viz": "backtrack-tree", "viz_input": {"mode": "letters", "digits": "23"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    private static final String[] KEYS =
        {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

    public List<String> letterCombinations(String digits) {
        List<String> res = new ArrayList<>();
        if (digits.isEmpty()) return res;
        build(digits, 0, new StringBuilder(), res);
        return res;
    }

    private void build(String d, int i, StringBuilder sb, List<String> res) {
        if (i == d.length()) {
            res.add(sb.toString());
            return;
        }
        for (char ch : KEYS[d.charAt(i) - '0'].toCharArray()) {
            sb.append(ch);
            build(d, i + 1, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
    }
}""",
   "python": """class Solution:
    KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
            "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

    def letterCombinations(self, digits):
        if not digits:
            return []
        res = []

        def build(i, cur):
            if i == len(digits):
                res.append(cur)
                return
            for ch in self.KEYS[digits[i]]:
                build(i + 1, cur + ch)

        build(0, "")
        return res""",
 },
 "wrong": {
   "note": "Has no empty-input check, so \"\" returns [\"\"] — one empty combination — "
           "instead of [].",
   "java": """import java.util.*;

class Solution {
    private static final String[] KEYS =
        {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

    public List<String> letterCombinations(String digits) {
        List<String> res = new ArrayList<>();
        build(digits, 0, new StringBuilder(), res);
        return res;
    }

    private void build(String d, int i, StringBuilder sb, List<String> res) {
        if (i == d.length()) {
            res.add(sb.toString());
            return;
        }
        for (char ch : KEYS[d.charAt(i) - '0'].toCharArray()) {
            sb.append(ch);
            build(d, i + 1, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 10
{
 "id": "n-queens",
 "limits": {"n": [1, 9]},
 "story": {
   "title": "The Stable Configuration",
   "brief": "<p>The last simulation answers the director. Model the system as an "
            "<em>n</em> × <em>n</em> resonance lattice. Every body you place pulls along its "
            "row, its column and both diagonals; two bodies on any shared line lock into "
            "resonance, and the whole system flings itself apart within a few orbits.</p>"
            "<p>A stable configuration places <em>n</em> bodies with no two on a shared "
            "line. The director wants every one of them, drawn as a lattice, so the climate "
            "team can test each for liquid water. Trying every arrangement and checking at "
            "the end is the brute force the last century's computers died on.</p>",
   "directive": "Return every placement of n non-attacking queens on an n×n board.",
   "reward": "There are stable configurations. In one of them, a planet keeps liquid water "
             "for fourteen hundred years at a time — and then loses it all at once."
 },
 "spec": {
   "statement": "<p>The <strong>n-queens</strong> puzzle is the problem of placing "
                "<code>n</code> queens on an <code>n x n</code> chessboard such that no two "
                "queens attack each other — no two share a row, a column or a diagonal.</p>"
                "<p>Given an integer <code>n</code>, return all distinct solutions to the "
                "n-queens puzzle, in any order. Each solution is a board configuration: a "
                "list of <code>n</code> strings, where <code>'Q'</code> is a queen and "
                "<code>'.'</code> an empty square.</p>",
   "examples": [
     {"input": "n = 4", "output": '[[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]]',
      "explain": "There are two distinct solutions to the 4-queens puzzle."},
     {"input": "n = 1", "output": '[["Q"]]', "explain": None},
   ],
   "constraints": ["1 <= n <= 9"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<String>> solveNQueens(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def solveNQueens(self, n: int) -> List[List[str]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "solveNQueens", "args": ["n"],
           "arg_types": {"n": "int"}, "compare": "unordered",
           "timeout": {"java": 10, "python": 10},
           "time_limit_ms": {"java": 150, "python": 1500}},
 "tests": [t({"n": n}, queens(n), n in (4, 1)) for n in [4, 1, 2, 3, 5, 6, 7, 8, 9]],
 "hints": [
   "Two queens in the same row attack each other, so every solution has exactly one queen "
   "per row. That turns the problem into: for each row in turn, which column?",
   "Place row by row and reject a square the moment it is attacked — never finish a board "
   "that is already broken. You need a fast 'is this square attacked?': columns, '\\' "
   "diagonals and '/' diagonals.",
   "Squares on one '\\' diagonal share r − c; on one '/' diagonal they share r + c. Keep "
   "three boolean arrays (or sets): cols[c], diag[r − c + n − 1], anti[r + c]. Place, "
   "recurse to r+1, unplace. At r == n, render the board. Checking whole boards at the "
   "end visits n^n of them — 387 million for n = 9.",
 ],
 "complexity": {"time": "O(n!)", "space": "O(n) besides the output"},
 "viz": "backtrack-tree", "viz_input": {"mode": "queens", "n": 4},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> res = new ArrayList<>();
        char[][] board = new char[n][n];
        for (char[] row : board) Arrays.fill(row, '.');
        place(0, board, new boolean[n], new boolean[2 * n - 1], new boolean[2 * n - 1], res);
        return res;
    }

    private void place(int r, char[][] board, boolean[] cols, boolean[] diag, boolean[] anti,
                       List<List<String>> res) {
        int n = board.length;
        if (r == n) {
            List<String> out = new ArrayList<>();
            for (char[] row : board) out.add(new String(row));
            res.add(out);
            return;
        }
        for (int c = 0; c < n; c++) {
            if (cols[c] || diag[r - c + n - 1] || anti[r + c]) continue;
            cols[c] = diag[r - c + n - 1] = anti[r + c] = true;
            board[r][c] = 'Q';
            place(r + 1, board, cols, diag, anti, res);
            board[r][c] = '.';
            cols[c] = diag[r - c + n - 1] = anti[r + c] = false;
        }
    }
}""",
   "python": """class Solution:
    def solveNQueens(self, n):
        res, cols = [], []
        used, diag, anti = set(), set(), set()

        def place(r):
            if r == n:
                res.append(["." * c + "Q" + "." * (n - c - 1) for c in cols])
                return
            for c in range(n):
                if c in used or r - c in diag or r + c in anti:
                    continue
                used.add(c); diag.add(r - c); anti.add(r + c); cols.append(c)
                place(r + 1)
                used.remove(c); diag.remove(r - c); anti.remove(r + c); cols.pop()

        place(0)
        return res""",
 },
 "wrong": {
   "note": "Checks columns and '\\' diagonals but forgets the '/' (r + c) diagonals, so "
           "boards with two queens on an anti-diagonal are accepted.",
   "java": """import java.util.*;

class Solution {
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> res = new ArrayList<>();
        char[][] board = new char[n][n];
        for (char[] row : board) Arrays.fill(row, '.');
        place(0, board, new boolean[n], new boolean[2 * n - 1], res);
        return res;
    }

    private void place(int r, char[][] board, boolean[] cols, boolean[] diag,
                       List<List<String>> res) {
        int n = board.length;
        if (r == n) {
            List<String> out = new ArrayList<>();
            for (char[] row : board) out.add(new String(row));
            res.add(out);
            return;
        }
        for (int c = 0; c < n; c++) {
            if (cols[c] || diag[r - c + n - 1]) continue;
            cols[c] = diag[r - c + n - 1] = true;
            board[r][c] = 'Q';
            place(r + 1, board, cols, diag, res);
            board[r][c] = '.';
            cols[c] = diag[r - c + n - 1] = false;
        }
    }
}""",
 },
 "slow": {
   "note": "Correct, but fills every row before checking anything: n^n complete boards, "
           "validated only at the end — no pruning.",
   "java": """import java.util.*;

class Solution {
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> res = new ArrayList<>();
        fill(0, new int[n], res);
        return res;
    }

    private void fill(int r, int[] q, List<List<String>> res) {
        int n = q.length;
        if (r == n) {
            if (valid(q)) {
                List<String> out = new ArrayList<>();
                for (int c : q) {
                    char[] row = new char[n];
                    Arrays.fill(row, '.');
                    row[c] = 'Q';
                    out.add(new String(row));
                }
                res.add(out);
            }
            return;
        }
        for (int c = 0; c < n; c++) {
            q[r] = c;
            fill(r + 1, q, res);
        }
    }

    private boolean valid(int[] q) {
        for (int i = 0; i < q.length; i++)
            for (int j = i + 1; j < q.length; j++)
                if (q[i] == q[j] || Math.abs(q[i] - q[j]) == j - i) return false;
        return true;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "THREE BODY SIMULATION",
 "title": "End of Chapter Nine",
 "text": "The search is finished, and it has an answer.\n\n"
         "Yes: there are orbits around three suns where water stays liquid. They are rare, "
         "they are narrow, and none of them lasts. A Stable Era of a few centuries, then the "
         "suns drift into a configuration no search can rescue, and the oceans boil or "
         "freeze in a season.\n\n"
         "The director reads the configurations one by one and says nothing for a long "
         "time. A civilisation raised under those suns would learn one thing above all "
         "others: that its home will not keep it. It would spend every Stable Era looking "
         "for a way out.\n\n"
         "The seed bank is not a gift. It is a reservation.\n\n"
         "Then the back channel, which has only ever answered, sends something first. Not a "
         "word for the hull. Not digits. A single unbroken stream, terabytes long, with no "
         "spaces and no punctuation and no repeated framing — a whole language at once, "
         "sent the way you would send a dictionary to someone you intend to talk to for a "
         "very long time.\n\n"
         "The linguists ask for one thing: a way to find where the words begin."
}

if __name__ == "__main__":
    apply(9, MISSIONS, cinematic=CINEMATIC)
