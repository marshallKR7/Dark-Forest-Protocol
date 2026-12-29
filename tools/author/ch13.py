#!/usr/bin/env python3
"""Chapter 13 — ACCELERATION, all 12 missions (1-D Dynamic Programming).

Every expected output comes from a DP that is first cross-checked against an
exhaustive search on random small inputs (every step sequence, every subset,
every substring, every split).

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import itertools
import random
import string
import sys
from bisect import bisect_left
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(13)
LOWER = string.ascii_lowercase
INT_MAX = 2**31 - 1


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def stairs(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def stairs_brute(n):
    if n <= 1:
        return 1
    return stairs_brute(n - 1) + stairs_brute(n - 2)


def min_cost(cost):
    a = b = 0  # cheapest cost to stand on step i-2, i-1
    for i in range(2, len(cost) + 1):
        a, b = b, min(b + cost[i - 1], a + cost[i - 2])
    return b


def min_cost_brute(cost):
    n = len(cost)
    best = [None]

    def go(i, paid):
        if i >= n:
            best[0] = paid if best[0] is None else min(best[0], paid)
            return
        go(i + 1, paid + cost[i])
        go(i + 2, paid + cost[i])

    go(0, 0)
    go(1, 0)
    return best[0]


def rob(nums):
    a = b = 0
    for x in nums:
        a, b = b, max(b, a + x)
    return b


def rob_brute(nums, circular=False):
    n, best = len(nums), 0
    for mask in range(1 << n):
        if mask & (mask >> 1):
            continue
        if circular and n > 1 and mask & 1 and mask >> (n - 1) & 1:
            continue
        best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
    return best


def rob2(nums):
    if len(nums) == 1:
        return nums[0]
    return max(rob(nums[1:]), rob(nums[:-1]))


def pal_spans(s):
    """(longest palindrome, number of palindromic substrings) by expanding centres."""
    best, count = s[:1], 0
    for c in range(2 * len(s) - 1):
        lo, hi = c // 2, (c + 1) // 2
        while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
            count += 1
            if hi - lo + 1 > len(best):
                best = s[lo:hi + 1]
            lo -= 1
            hi += 1
    return best, count


def pal_brute(s):
    subs = [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
    pals = [x for x in subs if x == x[::-1]]
    return max(len(x) for x in pals), len(pals)


def decodings(s):
    a, b = 1, (1 if s[0] != "0" else 0)  # ways for prefixes of length i-2, i-1
    for i in range(2, len(s) + 1):
        cur = b if s[i - 1] != "0" else 0
        if s[i - 2] == "1" or (s[i - 2] == "2" and s[i - 1] <= "6"):
            cur += a
        a, b = b, cur
    return b


def decodings_brute(s):
    codes = {str(i) for i in range(1, 27)}

    def go(i):
        if i == len(s):
            return 1
        total = 0
        for L in (1, 2):
            if s[i:i + L] in codes and i + L <= len(s):
                total += go(i + L)
        return total

    return go(0)


def coin_change(coins, amount):
    dp = [0] + [INT_MAX] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return -1 if dp[amount] == INT_MAX else dp[amount]


def coin_brute(coins, amount):
    """BFS over amounts still to pay."""
    seen, frontier, steps = {amount}, [amount], 0
    while frontier:
        if 0 in frontier:
            return steps
        nxt = []
        for a in frontier:
            for c in coins:
                if c <= a and a - c not in seen:
                    seen.add(a - c)
                    nxt.append(a - c)
        frontier, steps = nxt, steps + 1
    return -1


def max_product(nums):
    best = hi = lo = nums[0]
    for x in nums[1:]:
        hi, lo = max(x, hi * x, lo * x), min(x, hi * x, lo * x)
        best = max(best, hi)
    return best


def max_product_brute(nums):
    best = nums[0]
    for i in range(len(nums)):
        p = 1
        for j in range(i, len(nums)):
            p *= nums[j]
            best = max(best, p)
    return best


def word_break(s, words):
    ws = dict.fromkeys(words)
    longest = max(map(len, words))
    ok = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):
        for L in range(1, min(longest, i) + 1):
            if ok[i - L] and s[i - L:i] in ws:
                ok[i] = True
                break
    return ok[len(s)]


def word_break_brute(s, words):
    if not s:
        return True
    return any(s.startswith(w) and word_break_brute(s[len(w):], words) for w in words)


def lis(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)
        tails[i:i + 1] = [x]
    return len(tails)


def lis_brute(nums):
    n = len(nums)
    for size in range(n, 0, -1):
        for idx in itertools.combinations(range(n), size):
            if all(nums[idx[k]] < nums[idx[k + 1]] for k in range(size - 1)):
                return size
    return 0


def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    reach = 1
    for x in nums:
        reach |= reach << x
    return bool(reach >> (total // 2) & 1)


def can_partition_brute(nums):
    total = sum(nums)
    return any(2 * sum(c) == total for r in range(len(nums) + 1)
               for c in itertools.combinations(nums, r))


# ============================================================= generators

def product_safe(n, zero_p=0.05, big_p=0.08):
    """Values in [-10, 10] such that every subarray product fits in 32 bits
    (LeetCode's guarantee): mostly +-1, with zeros resetting the running product."""
    out, mag = [], 1
    for _ in range(n):
        r = rng.random()
        if r < zero_p:
            out.append(0)
            mag = 1
            continue
        if r < zero_p + big_p:
            v = rng.randint(2, 10)
            if mag * v > 2**30:
                v = 1
        else:
            v = 1
        mag *= v
        out.append(v if rng.random() < 0.5 else -v)
    return out


def rword(alpha, lo, hi):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def wb_case(alpha, nwords, wlo, whi, pieces, breakable):
    """A string made from dictionary words; optionally spoiled by one stray letter."""
    words = {}
    while len(words) < nwords:
        words.setdefault(rword(alpha, wlo, whi), None)
    words = list(words)
    s = "".join(rng.choice(words) for _ in range(pieces))
    if not breakable:
        pos = rng.randrange(len(s) + 1)
        s = s[:pos] + "z" + s[pos:]
    return s, words


def digits(n, alphabet="0123456789"):
    return "".join(rng.choice(alphabet) for _ in range(n))


# ============================================================ self-checks

def _selfcheck():
    for n in range(1, 26):
        assert stairs(n) == stairs_brute(n)
    for _ in range(800):
        cost = [rng.randint(0, 20) for _ in range(rng.randint(2, 10))]
        assert min_cost(cost) == min_cost_brute(cost)

        nums = [rng.randint(0, 20) for _ in range(rng.randint(1, 12))]
        assert rob(nums) == rob_brute(nums)
        assert rob2(nums) == rob_brute(nums, circular=True), nums

        s = rword(rng.choice(["ab", "abc", LOWER[:6]]), 1, 14)
        best, count = pal_spans(s)
        assert (len(best), count) == pal_brute(s) and best == best[::-1] and best in s

        d = digits(rng.randint(1, 14), rng.choice(["0123456789", "1226", "102", "12"]))
        assert decodings(d) == decodings_brute(d), d

        coins = rng.sample(range(1, 30), rng.randint(1, 4))
        amt = rng.randint(0, 60)
        assert coin_change(coins, amt) == coin_brute(coins, amt)

        arr = [rng.randint(-5, 5) for _ in range(rng.randint(1, 12))]
        assert max_product(arr) == max_product_brute(arr)

        s2, words = wb_case(rng.choice(["ab", "abc"]), rng.randint(1, 5), 1, 4, rng.randint(1, 5),
                            rng.random() < 0.5)
        assert word_break(s2, words) == word_break_brute(s2, words)

        seq = [rng.randint(-5, 5) for _ in range(rng.randint(1, 11))]
        assert lis(seq) == lis_brute(seq)

        part = [rng.randint(1, 12) for _ in range(rng.randint(1, 11))]
        assert can_partition(part) == can_partition_brute(part)
    print("self-checks ok")


_selfcheck()


# ================================================================== missions

def tests_of(cases, solve, names):
    return [t(dict(zip(names, args)), solve(*args), vis) for args, vis in cases]


def naive_note(what):
    return f"Correct, but {what} with plain recursion and no memo — the same subproblems " \
           f"are solved again and again, exponentially many times."


M_STAIRS = {
 "id": "climbing-stairs",
 "limits": {"n": [1, 45]},
 "story": {
   "title": "Pulse Sequences",
   "brief": "<p>The probe will ride a line of nuclear charges laid out ahead of it. Each "
            "detonation pushes the sail forward by either one charge position or two, "
            "depending on the yield the engineers dial in.</p>"
            "<p>The flight planners need the size of the search space before they can pick a "
            "schedule: starting before charge 1, in how many distinct sequences of one- and "
            "two-position pushes can the sail arrive exactly at charge <code>n</code>?</p>",
   "directive": "Return the number of distinct ways to climb to the top.",
   "reward": "For forty-five charges the count passes a billion. Nobody will choose by hand; "
             "the planners start writing the optimiser that afternoon."
 },
 "spec": {
   "statement": "<p>You are climbing a staircase. It takes <code>n</code> steps to reach the "
                "top.</p><p>Each time you can either climb <code>1</code> or <code>2</code> "
                "steps. In how many distinct ways can you climb to the top?</p>",
   "examples": [
     {"input": "n = 2", "output": "2", "explain": "1 step + 1 step, or 2 steps."},
     {"input": "n = 3", "output": "3", "explain": "1 + 1 + 1, 1 + 2, or 2 + 1."},
   ],
   "constraints": ["1 <= n <= 45"],
 },
 "starters": {
   "java": "class Solution {\n    public int climbStairs(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def climbStairs(self, n: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "climbStairs", "args": ["n"], "arg_types": {"n": "int"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 2000}},
 "tests": tests_of([((2,), True), ((3,), True), ((1,), False), ((4,), False), ((5,), False),
                    ((10,), False), ((20,), False), ((30,), False), ((38,), False), ((44,), False),
                    ((45,), False)], stairs, ["n"]),
 "hints": [
   "Think about the last move. To stand on step n you arrived either from step n - 1 (a "
   "1-step) or from step n - 2 (a 2-step), and those two groups of routes never overlap.",
   "So ways(n) = ways(n - 1) + ways(n - 2), with ways(1) = 1 and ways(2) = 2 — the "
   "Fibonacci numbers. Written as plain recursion, though, ways(45) recomputes the same "
   "small cases more than a billion times.",
   "Compute bottom-up and keep only the last two values: a = 1, b = 1; repeat n - 1 times: "
   "a, b = b, a + b; return b. O(n) time, O(1) space. (Memoised recursion is also O(n).)",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "stairs", "n": 7},
 "reference": {
   "java": """class Solution {
    public int climbStairs(int n) {
        int a = 1, b = 1;
        for (int i = 1; i < n; i++) {
            int c = a + b;
            a = b;
            b = c;
        }
        return b;
    }
}""",
   "python": """class Solution:
    def climbStairs(self, n):
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return b""",
 },
 "wrong": {
   "note": "Seeds a = 1, b = 2 (ways to reach steps 1 and 2) but stops the loop one step "
           "early, so every n >= 3 is answered with ways(n - 1).",
   "java": """class Solution {
    public int climbStairs(int n) {
        if (n == 1) return 1;
        int a = 1, b = 2;
        for (int i = 3; i < n; i++) {
            int c = a + b;
            a = b;
            b = c;
        }
        return b;
    }
}""",
 },
 "slow": {
   "note": naive_note("computes ways(n - 1) + ways(n - 2)"),
   "java": """class Solution {
    public int climbStairs(int n) {
        if (n <= 2) return n;
        return climbStairs(n - 1) + climbStairs(n - 2);
    }
}""",
 },
}

MC_EX2 = [1, 100, 1, 1, 1, 100, 1, 1, 100, 1]

M_MINCOST = {
 "id": "min-cost-climbing-stairs",
 "limits": {"cost.length": [2, 1000], "cost[i]": [0, 999]},
 "story": {
   "title": "Cheapest Ignition",
   "brief": "<p>Every charge position has an ignition cost — the fuel and wear of firing the "
            "charge there. When the sail is at position <code>i</code> and that charge "
            "fires (cost <code>cost[i]</code>), the sail moves forward one or two "
            "positions.</p>"
            "<p>The sail may start at position 0 or position 1 for free, and the run is done "
            "once it moves past the last position. What is the cheapest total cost of "
            "getting past the end of the line?</p>",
   "directive": "Return the minimum cost to reach the top of the floor.",
   "reward": "The cheapest schedule skips every expensive charge it can. The engineers stop "
             "manufacturing the high-yield ones — the optimiser never fires them."
 },
 "spec": {
   "statement": "<p>You are given an integer array <code>cost</code> where "
                "<code>cost[i]</code> is the cost of <code>i<sup>th</sup></code> step on a "
                "staircase. Once you pay the cost, you can either climb one or two steps.</p>"
                "<p>You can either start from the step with index <code>0</code>, or the step "
                "with index <code>1</code>.</p>"
                "<p>Return <em>the minimum cost to reach the top of the floor</em> (the "
                "position just past the last step).</p>",
   "examples": [
     {"input": "cost = [10,15,20]", "output": "15",
      "explain": "Start at index 1, pay 15 and climb two steps to the top."},
     {"input": "cost = [1,100,1,1,1,100,1,1,100,1]", "output": "6",
      "explain": "Start at index 0 and pay only the 1s: indices 0, 2, 4, 6, 7 and 9."},
   ],
   "constraints": ["2 <= cost.length <= 1000", "0 <= cost[i] <= 999"],
 },
 "starters": {
   "java": "class Solution {\n    public int minCostClimbingStairs(int[] cost) {\n        \n    }\n}",
   "python": "class Solution:\n    def minCostClimbingStairs(self, cost: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "minCostClimbingStairs", "args": ["cost"],
           "arg_types": {"cost": "int[]"}, "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 2000}},
 "tests": tests_of([(([10, 15, 20],), True), ((MC_EX2,), True),
                    (([0, 0],), False), (([5, 10],), False), (([10, 5],), False),
                    (([0, 1, 2, 2],), False), (([1, 1, 1, 1],), False),
                    *[(([rng.randint(0, 999) for _ in range(n)],), False) for n in (3, 7, 20, 60)],
                    (([rng.randint(0, 999) for _ in range(1000)],), False),
                    (([999] * 1000,), False),
                    (([rng.choice([0, 999]) for _ in range(1000)],), False)],
                   min_cost, ["cost"]),
 "hints": [
   "Let dp[i] be the cheapest way to <em>stand</em> on position i (before paying there). "
   "You can reach i from i - 1 (paying cost[i - 1]) or from i - 2 (paying cost[i - 2]).",
   "dp[0] = dp[1] = 0 because you may start on either. The top is position n — one past "
   "the last step — and you can jump there from n - 1 or n - 2. Answering dp[n - 1] forces "
   "you to land on the last step.",
   "dp[i] = min(dp[i - 1] + cost[i - 1], dp[i - 2] + cost[i - 2]) for i = 2..n; return "
   "dp[n]. Only two previous values are needed: O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "mincost", "cost": MC_EX2},
 "reference": {
   "java": """class Solution {
    public int minCostClimbingStairs(int[] cost) {
        int a = 0, b = 0;
        for (int i = 2; i <= cost.length; i++) {
            int c = Math.min(b + cost[i - 1], a + cost[i - 2]);
            a = b;
            b = c;
        }
        return b;
    }
}""",
   "python": """class Solution:
    def minCostClimbingStairs(self, cost):
        a = b = 0
        for i in range(2, len(cost) + 1):
            a, b = b, min(b + cost[i - 1], a + cost[i - 2])
        return b""",
 },
 "wrong": {
   "note": "Treats the last step as the goal: dp[i] = cost[i] + min(dp[i-1], dp[i-2]) and "
           "returns dp[n-1], so the sail is forced to fire the final charge.",
   "java": """class Solution {
    public int minCostClimbingStairs(int[] cost) {
        int n = cost.length;
        int[] dp = new int[n];
        dp[0] = cost[0];
        dp[1] = cost[1];
        for (int i = 2; i < n; i++) dp[i] = cost[i] + Math.min(dp[i - 1], dp[i - 2]);
        return dp[n - 1];
    }
}""",
 },
 "slow": {
   "note": naive_note("tries both moves from every position"),
   "java": """class Solution {
    private int[] cost;

    public int minCostClimbingStairs(int[] cost) {
        this.cost = cost;
        return Math.min(from(0), from(1));
    }

    private int from(int i) {
        if (i >= cost.length) return 0;
        return cost[i] + Math.min(from(i + 1), from(i + 2));
    }
}""",
 },
}

M_ROB = {
 "id": "house-robber",
 "limits": {"nums.length": [1, 100], "nums[i]": [0, 400]},
 "story": {
   "title": "Charge Harvest",
   "brief": "<p>The charges along the flight line have different yields, and the sail can "
            "take any of them — but never two that sit next to each other. Back-to-back "
            "detonations would overlap their shock fronts and shred the sail.</p>"
            "<p>Given the yield of each charge in order, what is the greatest total yield "
            "the sail can collect without firing two adjacent charges?</p>",
   "directive": "Return the maximum amount you can rob without robbing adjacent houses.",
   "reward": "The optimal firing pattern is irregular — sometimes two charges are skipped "
             "in a row. Simply firing every other charge would have left a fifth of the "
             "thrust behind."
 },
 "spec": {
   "statement": "<p>You are a professional robber planning to rob houses along a street. Each "
                "house has a certain amount of money stashed; the only constraint stopping "
                "you from robbing each of them is that adjacent houses have security systems "
                "connected, and <strong>it will automatically contact the police if two "
                "adjacent houses were broken into on the same night</strong>.</p>"
                "<p>Given an integer array <code>nums</code> representing the amount of money "
                "of each house, return <em>the maximum amount of money you can rob tonight "
                "<strong>without alerting the police</strong></em>.</p>",
   "examples": [
     {"input": "nums = [1,2,3,1]", "output": "4",
      "explain": "Rob house 1 (money = 1) and then house 3 (money = 3): 1 + 3 = 4."},
     {"input": "nums = [2,7,9,3,1]", "output": "12",
      "explain": "Rob houses 1, 3 and 5: 2 + 9 + 1 = 12."},
   ],
   "constraints": ["1 <= nums.length <= 100", "0 <= nums[i] <= 400"],
 },
 "starters": {
   "java": "class Solution {\n    public int rob(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def rob(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "rob", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 2000}},
 "tests": tests_of([(([1, 2, 3, 1],), True), (([2, 7, 9, 3, 1],), True),
                    (([5],), False), (([0],), False), (([2, 1, 1, 2],), False),
                    (([1, 3, 1, 3, 100],), False), (([4, 1, 2, 7, 5, 3, 1],), False),
                    *[(([rng.randint(0, 400) for _ in range(n)],), False) for n in (3, 8, 15, 40)],
                    (([rng.randint(0, 400) for _ in range(100)],), False),
                    (([400] * 100,), False),
                    (([rng.choice([0, 1, 400]) for _ in range(100)],), False)],
                   rob, ["nums"]),
 "hints": [
   "At each house you either rob it — then the previous house is off-limits — or skip it "
   "and keep whatever was best up to the previous house. Taking every other house is not "
   "always best: sometimes skipping two in a row wins.",
   "best(i) = max(best(i - 1), best(i - 2) + nums[i]). Plain recursion on this recomputes "
   "the same prefixes exponentially often; fill it left to right instead.",
   "Keep two running values, rob1 (best up to i - 2) and rob2 (best up to i - 1): for each "
   "x, rob1, rob2 = rob2, max(rob2, rob1 + x). Return rob2. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "rob", "nums": [2, 7, 9, 3, 1, 8, 4]},
 "reference": {
   "java": """class Solution {
    public int rob(int[] nums) {
        int a = 0, b = 0;
        for (int x : nums) {
            int c = Math.max(b, a + x);
            a = b;
            b = c;
        }
        return b;
    }
}""",
   "python": """class Solution:
    def rob(self, nums):
        a = b = 0
        for x in nums:
            a, b = b, max(b, a + x)
        return b""",
 },
 "wrong": {
   "note": "Only compares robbing every even-indexed house with every odd-indexed one, "
           "missing patterns that skip two houses in a row.",
   "java": """class Solution {
    public int rob(int[] nums) {
        int even = 0, odd = 0;
        for (int i = 0; i < nums.length; i++) {
            if (i % 2 == 0) even += nums[i];
            else odd += nums[i];
        }
        return Math.max(even, odd);
    }
}""",
 },
 "slow": {
   "note": naive_note("tries robbing or skipping every house"),
   "java": """class Solution {
    public int rob(int[] nums) {
        return best(nums, nums.length - 1);
    }

    private int best(int[] nums, int i) {
        if (i < 0) return 0;
        return Math.max(best(nums, i - 1), best(nums, i - 2) + nums[i]);
    }
}""",
 },
}

M_ROB2 = {
 "id": "house-robber-ii",
 "limits": {"nums.length": [1, 100], "nums[i]": [0, 1000]},
 "story": {
   "title": "The Ring Test",
   "brief": "<p>Before the real launch, the sail is tested on a ring track: charges laid in "
            "a closed loop, so the last charge sits right beside the first. The same rule "
            "holds — never fire two neighbours — and on a ring the first and last charges "
            "are neighbours too.</p>"
            "<p>Given the yields around the ring, what is the greatest total the sail can "
            "collect?</p>",
   "directive": "Return the maximum amount you can rob when the houses form a circle.",
   "reward": "The ring test passes on the first run. The track had a single charge on one "
             "trial loop, and the optimiser still fired it — an edge case two of the "
             "engineers' own scripts got wrong."
 },
 "spec": {
   "statement": "<p>You are a professional robber planning to rob houses along a street. Each "
                "house has a certain amount of money stashed. All houses at this place are "
                "<strong>arranged in a circle</strong>. That means the first house is the "
                "neighbor of the last one. Meanwhile, adjacent houses have a security system "
                "connected, and <strong>it will automatically contact the police if two "
                "adjacent houses were broken into on the same night</strong>.</p>"
                "<p>Given an integer array <code>nums</code> representing the amount of money "
                "of each house, return <em>the maximum amount of money you can rob tonight "
                "<strong>without alerting the police</strong></em>.</p>",
   "examples": [
     {"input": "nums = [2,3,2]", "output": "3",
      "explain": "You cannot rob house 1 (money = 2) and then house 3 (money = 2), because "
                 "they are adjacent houses."},
     {"input": "nums = [1,2,3,1]", "output": "4",
      "explain": "Rob house 1 (money = 1) and then house 3 (money = 3): 1 + 3 = 4."},
     {"input": "nums = [1,2,3]", "output": "3", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 100", "0 <= nums[i] <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public int rob(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def rob(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "rob", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 2000}},
 "tests": tests_of([(([2, 3, 2],), True), (([1, 2, 3, 1],), True), (([1, 2, 3],), True),
                    (([5],), False), (([0],), False), (([1, 2],), False), (([2, 1],), False),
                    (([200, 3, 140, 20, 10],), False), (([1, 3, 1, 3, 100],), False),
                    *[(([rng.randint(0, 1000) for _ in range(n)],), False) for n in (4, 9, 16, 41)],
                    (([rng.randint(0, 1000) for _ in range(100)],), False),
                    (([1000] * 99,), False),
                    (([rng.choice([0, 1000]) for _ in range(100)],), False)],
                   rob2, ["nums"]),
 "hints": [
   "On a ring you can never take both the first and the last house. That leaves two "
   "straight-line problems: houses 0..n-2 (the last is excluded) and houses 1..n-1 (the "
   "first is excluded).",
   "Run the House Robber solution on each slice and take the larger answer. Check the "
   "smallest input: with one house both slices are empty — but the answer is that house.",
   "if len(nums) == 1: return nums[0]; return max(rob_line(nums[1:]), rob_line(nums[:-1])). "
   "Two O(n) passes, O(1) extra space if you pass index ranges instead of slices.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "rob2", "nums": [200, 3, 140, 20, 10, 90]},
 "reference": {
   "java": """class Solution {
    public int rob(int[] nums) {
        int n = nums.length;
        if (n == 1) return nums[0];
        return Math.max(line(nums, 0, n - 2), line(nums, 1, n - 1));
    }

    private int line(int[] nums, int lo, int hi) {
        int a = 0, b = 0;
        for (int i = lo; i <= hi; i++) {
            int c = Math.max(b, a + nums[i]);
            a = b;
            b = c;
        }
        return b;
    }
}""",
   "python": """class Solution:
    def rob(self, nums):
        def line(xs):
            a = b = 0
            for x in xs:
                a, b = b, max(b, a + x)
            return b

        if len(nums) == 1:
            return nums[0]
        return max(line(nums[1:]), line(nums[:-1]))""",
 },
 "wrong": {
   "note": "Splits the ring into the two slices but forgets the one-house ring, where both "
           "slices are empty and it answers 0.",
   "java": """class Solution {
    public int rob(int[] nums) {
        int n = nums.length;
        return Math.max(line(nums, 0, n - 2), line(nums, 1, n - 1));
    }

    private int line(int[] nums, int lo, int hi) {
        int a = 0, b = 0;
        for (int i = lo; i <= hi; i++) {
            int c = Math.max(b, a + nums[i]);
            a = b;
            b = c;
        }
        return b;
    }
}""",
 },
 "slow": {
   "note": naive_note("handles each slice by trying to rob or skip every house"),
   "java": """class Solution {
    public int rob(int[] nums) {
        int n = nums.length;
        if (n == 1) return nums[0];
        return Math.max(best(nums, 0, n - 2), best(nums, 1, n - 1));
    }

    private int best(int[] nums, int lo, int i) {
        if (i < lo) return 0;
        return Math.max(best(nums, lo, i - 1), best(nums, lo, i - 2) + nums[i]);
    }
}""",
 },
}


def pal_text(n, alpha):
    return "".join(rng.choice(alpha) for _ in range(n))


def embed_palindrome(n, half, alpha):
    """Random text with one long EVEN palindrome hidden in the middle."""
    core = pal_text(half, alpha)
    core = core + core[::-1]
    pad = n - len(core)
    left = pal_text(pad // 2, alpha)
    return left + core + pal_text(pad - pad // 2, alpha)


LPS_EXTRA = [("babad", True), ("cbbd", True), ("a", False), ("ac", False), ("aaaa", False),
             ("abacdfgdcaba", False), ("forgeeksskeegfor", False), ("Aa1aA", False),
             (pal_text(60, "ab"), False), (pal_text(300, "abc"), False),
             (embed_palindrome(1000, 150, LOWER), False), ("a" * 1000, False),
             ("ab" * 500, False), (pal_text(1000, "ab"), False),
             (pal_text(1000, string.ascii_letters + string.digits), False)]


def lps_tests():
    return [t({"s": s}, pal_spans(s)[0], vis) for s, vis in LPS_EXTRA]


M_LPS = {
 "id": "longest-palindromic-substring",
 "limits": {"s.length": [1, 1000]},
 "story": {
   "title": "Symmetric Burn",
   "brief": "<p>The sail's telemetry comes back as a string of status codes, one per "
            "detonation. A burn is stable when its record reads the same forwards and "
            "backwards — the push on one side of the sail mirrored by the push on the "
            "other.</p>"
            "<p>Find the longest stretch of the record that is symmetric. If several are "
            "equally long, any of them is fine.</p>",
   "directive": "Return the longest palindromic substring of s.",
   "reward": "The longest stable stretch covers a third of the test burn, and it sits in the "
             "middle of the run — exactly where the engineers moved the heaviest charges."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code>, return <em>the longest palindromic "
                "substring</em> in <code>s</code>. If there are several of the same maximum "
                "length, any one of them is accepted.</p>",
   "examples": [
     {"input": 's = "babad"', "output": '"bab"', "explain": '"aba" is also a valid answer.'},
     {"input": 's = "cbbd"', "output": '"bb"', "explain": None},
   ],
   "constraints": ["1 <= s.length <= 1000", "s consist of only digits and English letters."],
 },
 "starters": {
   "java": "class Solution {\n    public String longestPalindrome(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def longestPalindrome(self, s: str) -> str:\n        pass",
 },
 "judge": {"kind": "function", "entry": "longestPalindrome", "args": ["s"], "arg_types": {"s": "string"},
           "compare": "custom:longest_palindrome_substring", "timeout": {"java": 12, "python": 30}},
 "tests": lps_tests(),
 "hints": [
   "Checking every substring is O(n²) substrings × O(n) to test each: O(n³) — it scrapes "
   "by at n = 1000, but an interviewer will ask for better. Instead, grow palindromes from "
   "the inside: every palindrome has a centre, and extending a "
   "palindrome by one matching character on each side keeps it a palindrome.",
   "There are 2n - 1 centres: each character (odd lengths, like \"aba\") and each gap "
   "between two characters (even lengths, like \"abba\"). Forgetting the even centres "
   "misses answers such as \"bb\".",
   "For each centre, set lo, hi and expand while lo >= 0, hi < n and s[lo] == s[hi]; keep "
   "the widest span seen. O(n²) time, O(1) extra space. (A boolean DP table is also O(n²); "
   "Manacher's algorithm is O(n).)",
 ],
 "complexity": {"time": "O(n²)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "palindrome", "s": "cabbacbab", "want": "longest"},
 "reference": {
   "java": """class Solution {
    public String longestPalindrome(String s) {
        int bestLo = 0, bestLen = 1;
        for (int c = 0; c < 2 * s.length() - 1; c++) {
            int lo = c / 2, hi = (c + 1) / 2;
            while (lo >= 0 && hi < s.length() && s.charAt(lo) == s.charAt(hi)) {
                lo--;
                hi++;
            }
            if (hi - lo - 1 > bestLen) {
                bestLen = hi - lo - 1;
                bestLo = lo + 1;
            }
        }
        return s.substring(bestLo, bestLo + bestLen);
    }
}""",
   "python": """class Solution:
    def longestPalindrome(self, s):
        best = s[0]
        for c in range(2 * len(s) - 1):
            lo, hi = c // 2, (c + 1) // 2
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                lo -= 1
                hi += 1
            if hi - lo - 1 > len(best):
                best = s[lo + 1:hi]
        return best""",
 },
 "wrong": {
   "note": "Expands only around single characters, so even-length palindromes such as "
           "\"bb\" or \"abba\" are never found.",
   "java": """class Solution {
    public String longestPalindrome(String s) {
        int bestLo = 0, bestLen = 1;
        for (int c = 0; c < s.length(); c++) {
            int lo = c, hi = c;
            while (lo >= 0 && hi < s.length() && s.charAt(lo) == s.charAt(hi)) {
                lo--;
                hi++;
            }
            if (hi - lo - 1 > bestLen) {
                bestLen = hi - lo - 1;
                bestLo = lo + 1;
            }
        }
        return s.substring(bestLo, bestLo + bestLen);
    }
}""",
 }
}

PS_CASES = [("abc", True), ("aaa", True), ("a", False), ("ab", False), ("aba", False),
            ("abba", False), ("abccba", False), ("racecar", False),
            (pal_text(50, "ab"), False), (pal_text(500, "abc"), False),
            (pal_text(1000, LOWER), False), ("a" * 1000, False), ("ab" * 500, False),
            (embed_palindrome(1000, 200, "ab"), False)]

M_PALCOUNT = {
 "id": "palindromic-substrings",
 "limits": {"s.length": [1, 1000]},
 "story": {
   "title": "Stability Index",
   "brief": "<p>One long stable stretch is not enough for the certification board. They want "
            "a stability index for each test burn: the number of symmetric stretches of any "
            "length in its telemetry record.</p>"
            "<p>Count every substring that reads the same forwards and backwards. Stretches "
            "at different positions count separately, even if their codes are identical.</p>",
   "directive": "Return the number of palindromic substrings in s.",
   "reward": "The index for the final configuration is the highest the board has ever "
             "certified. They sign off with a note in the margin: 'too symmetric to be "
             "accidental'."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code>, return <em>the number of <strong>palindromic "
                "substrings</strong> in it</em>.</p>"
                "<p>A string is a <strong>palindrome</strong> when it reads the same backward "
                "as forward. A <strong>substring</strong> is a contiguous sequence of "
                "characters within the string; substrings at different positions count "
                "separately.</p>",
   "examples": [
     {"input": 's = "abc"', "output": "3", "explain": 'Three palindromic strings: "a", "b", "c".'},
     {"input": 's = "aaa"', "output": "6",
      "explain": 'Six palindromic strings: "a", "a", "a", "aa", "aa", "aaa".'},
   ],
   "constraints": ["1 <= s.length <= 1000", "s consists of lowercase English letters."],
 },
 "starters": {
   "java": "class Solution {\n    public int countSubstrings(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def countSubstrings(self, s: str) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "countSubstrings", "args": ["s"], "arg_types": {"s": "string"},
           "compare": "exact", "timeout": {"java": 12, "python": 30}},
 "tests": [t({"s": s}, pal_spans(s)[1], vis) for s, vis in PS_CASES],
 "hints": [
   "Testing all O(n²) substrings one by one costs O(n³) — it still passes at n = 1000, but "
   "it is not the answer an interviewer wants. Every palindrome has a centre: stand at a "
   "centre and expand outwards one matching pair at a time, and each successful step is "
   "one more palindromic substring.",
   "There are 2n - 1 centres — n characters for odd lengths and n - 1 gaps for even "
   "lengths. Counting only the odd centres misses \"aa\", \"abba\" and every other even "
   "palindrome.",
   "count = 0; for each centre (lo, hi): while lo >= 0 and hi < n and s[lo] == s[hi]: "
   "count++, lo--, hi++. O(n²) time, O(1) space.",
 ],
 "complexity": {"time": "O(n²)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "palindrome", "s": "aabaa", "want": "count"},
 "reference": {
   "java": """class Solution {
    public int countSubstrings(String s) {
        int count = 0;
        for (int c = 0; c < 2 * s.length() - 1; c++) {
            int lo = c / 2, hi = (c + 1) / 2;
            while (lo >= 0 && hi < s.length() && s.charAt(lo) == s.charAt(hi)) {
                count++;
                lo--;
                hi++;
            }
        }
        return count;
    }
}""",
   "python": """class Solution:
    def countSubstrings(self, s):
        count = 0
        for c in range(2 * len(s) - 1):
            lo, hi = c // 2, (c + 1) // 2
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                count += 1
                lo -= 1
                hi += 1
        return count""",
 },
 "wrong": {
   "note": "Expands only around single characters, so every even-length palindrome (\"aa\", "
           "\"abba\") goes uncounted.",
   "java": """class Solution {
    public int countSubstrings(String s) {
        int count = 0;
        for (int c = 0; c < s.length(); c++) {
            int lo = c, hi = c;
            while (lo >= 0 && hi < s.length() && s.charAt(lo) == s.charAt(hi)) {
                count++;
                lo--;
                hi++;
            }
        }
        return count;
    }
}""",
 }
}


def decode_case(s):
    v = decodings(s)
    assert v <= INT_MAX, (s, v)
    return s


DEC_CASES = [("12", True), ("226", True), ("06", True), ("0", False), ("10", False),
             ("27", False), ("100", False), ("101", False), ("11106", False), ("2611055971756562", False),
             ("1201234", False), ("230", False),
             *[(decode_case(digits(n, "123456789")), False) for n in (20, 60, 100)],
             (decode_case(digits(100)), False),
             (decode_case("226" * 19), False),
             (decode_case("1" * 45), False), (decode_case("2" * 44 + "6"), False),
             (decode_case("1" * 60 + "30"), False)]

M_DECODE = {
 "id": "decode-ways",
 "limits": {"s.length": [1, 100]},
 "story": {
   "title": "Ignition Codes",
   "brief": "<p>The detonation schedule is uplinked as a bare string of digits. Each charge "
            "is named by a letter, and the letters are sent as numbers: <code>'A'</code> is "
            "<code>1</code>, <code>'B'</code> is <code>2</code>, … <code>'Z'</code> is "
            "<code>26</code>. Nobody thought to send separators.</p>"
            "<p>Before trusting a transmission the flight computer needs to know how "
            "ambiguous it is: in how many different ways can the digit string be split into "
            "valid letter codes? A code never has a leading zero, so <code>\"06\"</code> is "
            "not 6.</p>",
   "directive": "Return the number of ways to decode the digit string.",
   "reward": "Most transmissions decode one way only. One decodes in three, and two of "
             "those would have fired the wrong charge. The uplink protocol gets separators "
             "the same day."
 },
 "spec": {
   "statement": "<p>A message containing letters from <code>A-Z</code> can be encoded into "
                "numbers using the mapping <code>'A' -&gt; \"1\"</code>, <code>'B' -&gt; "
                "\"2\"</code>, ..., <code>'Z' -&gt; \"26\"</code>.</p>"
                "<p>To decode an encoded message, all the digits must be grouped and mapped "
                "back into letters using the reverse of the mapping (there may be multiple "
                "ways). For example, <code>\"11106\"</code> can be mapped into "
                "<code>\"AAJF\"</code> with the grouping <code>(1 1 10 6)</code> or "
                "<code>\"KJF\"</code> with <code>(11 10 6)</code>. The grouping "
                "<code>(1 11 06)</code> is invalid because <code>\"06\"</code> cannot be "
                "mapped into <code>'F'</code>.</p>"
                "<p>Given a string <code>s</code> containing only digits, return <em>the "
                "<strong>number</strong> of ways to <strong>decode</strong> it</em>. The test "
                "cases are generated so that the answer fits in a <strong>32-bit</strong> "
                "integer.</p>",
   "examples": [
     {"input": 's = "12"', "output": "2", "explain": '"AB" (1 2) or "L" (12).'},
     {"input": 's = "226"', "output": "3", "explain": '"BZ" (2 26), "VF" (22 6), or "BBF" (2 2 6).'},
     {"input": 's = "06"', "output": "0",
      "explain": '"06" cannot be mapped to "F" because of the leading zero ("6" is different '
                 'from "06").'},
   ],
   "constraints": ["1 <= s.length <= 100", "s contains only digits and may contain leading zero(s)."],
 },
 "starters": {
   "java": "class Solution {\n    public int numDecodings(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def numDecodings(self, s: str) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "numDecodings", "args": ["s"], "arg_types": {"s": "string"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 2000}},
 "tests": [t({"s": s}, decodings(s), vis) for s, vis in DEC_CASES],
 "hints": [
   "Look at the end of the string. The last letter came either from the last digit alone "
   "(allowed unless it is '0') or from the last two digits together (allowed if they form "
   "10..26). So ways(i) builds on ways(i - 1) and ways(i - 2).",
   "A two-digit code must start with '1', or with '2' followed by '0'..'6'. \"06\", \"00\" "
   "and \"30\" are not codes. Plain recursion over these choices explodes on long runs "
   "of '1's; fill the table from the left.",
   "a = 1 (empty prefix), b = 1 if s[0] != '0' else 0. For i = 2..n: cur = (b if s[i-1] != "
   "'0' else 0) + (a if s[i-2:i] is in \"10\"..\"26\" else 0); a, b = b, cur. Return b. O(n) "
   "time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "decode", "s": "2261023"},
 "reference": {
   "java": """class Solution {
    public int numDecodings(String s) {
        int a = 1, b = s.charAt(0) == '0' ? 0 : 1;
        for (int i = 2; i <= s.length(); i++) {
            int cur = s.charAt(i - 1) == '0' ? 0 : b;
            char p = s.charAt(i - 2), q = s.charAt(i - 1);
            if (p == '1' || (p == '2' && q <= '6')) cur += a;
            a = b;
            b = cur;
        }
        return b;
    }
}""",
   "python": """class Solution:
    def numDecodings(self, s):
        a, b = 1, (0 if s[0] == "0" else 1)
        for i in range(2, len(s) + 1):
            cur = 0 if s[i - 1] == "0" else b
            if 10 <= int(s[i - 2:i]) <= 26:
                cur += a
            a, b = b, cur
        return b""",
 },
 "wrong": {
   "note": "Accepts any two digits up to 26 as a code, including \"06\" — a leading zero is "
           "not a letter.",
   "java": """class Solution {
    public int numDecodings(String s) {
        int a = 1, b = s.charAt(0) == '0' ? 0 : 1;
        for (int i = 2; i <= s.length(); i++) {
            int cur = s.charAt(i - 1) == '0' ? 0 : b;
            int two = Integer.parseInt(s.substring(i - 2, i));
            if (two <= 26) cur += a;
            a = b;
            b = cur;
        }
        return b;
    }
}""",
 },
 "slow": {
   "note": naive_note("tries a one-digit and a two-digit code at every position"),
   "java": """class Solution {
    public int numDecodings(String s) {
        return ways(s, 0);
    }

    private int ways(String s, int i) {
        if (i == s.length()) return 1;
        if (s.charAt(i) == '0') return 0;
        int total = ways(s, i + 1);
        if (i + 1 < s.length() && (s.charAt(i) == '1' || (s.charAt(i) == '2' && s.charAt(i + 1) <= '6')))
            total += ways(s, i + 2);
        return total;
    }
}""",
 },
}

CC_CASES = [(([1, 2, 5], 11), True), (([2], 3), True), (([1], 0), True),
            (([1, 3, 4], 6), False), (([2, 5], 6), False), (([186, 419, 83, 408], 6249), False),
            (([2147483647], 2), False), (([1, 2147483647], 2), False), (([3, 7, 405, 436], 8839), False),
            (([474, 83, 404, 3], 264), False), (([5, 10], 3), False),
            *[((rng.sample(range(1, 200), k), rng.randint(500, 10000)), False) for k in (2, 5, 12)],
            ((rng.sample(range(50, 10000), 12), 10000), False),
            (([1], 10000), False), (([7, 11], 10000), False), (([9973, 9967], 10000), False)]

M_COINS = {
 "id": "coin-change",
 "limits": {"coins.length": [1, 12], "coins[i]": [1, INT_MAX], "amount": [0, 10000]},
 "story": {
   "title": "Charge Yields",
   "brief": "<p>The factory can only build charges in a few fixed yields, and it can build "
            "as many of each as the flight needs. Every detonation adds its yield to the "
            "sail's total impulse; the profile calls for exactly <code>amount</code> units "
            "— no more, no less.</p>"
            "<p>Fewer charges means less mass on the line and fewer chances for a dud. What "
            "is the smallest number of charges whose yields add up to exactly "
            "<code>amount</code>? If no combination does, answer <code>-1</code>.</p>",
   "directive": "Return the fewest coins that make up amount, or -1.",
   "reward": "The optimiser beats the factory's own plan by eleven charges. The factory's "
             "plan always grabbed the biggest charge that still fit — and the biggest "
             "charge is not always part of the best set."
 },
 "spec": {
   "statement": "<p>You are given an integer array <code>coins</code> representing coins of "
                "different denominations and an integer <code>amount</code> representing a "
                "total amount of money.</p>"
                "<p>Return <em>the fewest number of coins that you need to make up that "
                "amount</em>. If that amount of money cannot be made up by any combination of "
                "the coins, return <code>-1</code>.</p>"
                "<p>You may assume that you have an infinite number of each kind of coin.</p>",
   "examples": [
     {"input": "coins = [1,2,5], amount = 11", "output": "3", "explain": "11 = 5 + 5 + 1"},
     {"input": "coins = [2], amount = 3", "output": "-1", "explain": None},
     {"input": "coins = [1], amount = 0", "output": "0", "explain": None},
   ],
   "constraints": ["1 <= coins.length <= 12", "1 <= coins[i] <= 2^31 - 1", "0 <= amount <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int coinChange(int[] coins, int amount) {\n        \n    }\n}",
   "python": "class Solution:\n    def coinChange(self, coins: List[int], amount: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "coinChange", "args": ["coins", "amount"],
           "arg_types": {"coins": "int[]", "amount": "int"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": tests_of(CC_CASES, coin_change, ["coins", "amount"]),
 "hints": [
   "Taking the largest coin that fits is not safe: with coins [1, 3, 4] and amount 6, "
   "greedy pays 4 + 1 + 1 but 3 + 3 is better. You have to consider every last coin.",
   "fewest(a) = 1 + min over coins c <= a of fewest(a - c), with fewest(0) = 0. Plain "
   "recursion recomputes the same amounts endlessly; there are only amount + 1 distinct "
   "subproblems.",
   "dp = [0] + [inf] * amount; for a in 1..amount: for c in coins: if c <= a: dp[a] = "
   "min(dp[a], dp[a - c] + 1). Return dp[amount] or -1 if it is still inf. O(amount × "
   "coins) time, O(amount) space. In Java, compare c <= a before subtracting: coins go up "
   "to 2^31 - 1.",
 ],
 "complexity": {"time": "O(amount · coins)", "space": "O(amount)"},
 "viz": "dp-1d", "viz_input": {"mode": "coins", "coins": [1, 3, 4], "amount": 6},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int coinChange(int[] coins, int amount) {
        int[] dp = new int[amount + 1];
        Arrays.fill(dp, Integer.MAX_VALUE);
        dp[0] = 0;
        for (int a = 1; a <= amount; a++)
            for (int c : coins)
                if (c <= a && dp[a - c] != Integer.MAX_VALUE && dp[a - c] + 1 < dp[a])
                    dp[a] = dp[a - c] + 1;
        return dp[amount] == Integer.MAX_VALUE ? -1 : dp[amount];
    }
}""",
   "python": """class Solution:
    def coinChange(self, coins, amount):
        INF = amount + 1
        dp = [0] + [INF] * amount
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and dp[a - c] + 1 < dp[a]:
                    dp[a] = dp[a - c] + 1
        return -1 if dp[amount] == INF else dp[amount]""",
 },
 "wrong": {
   "note": "Greedy: always takes the largest coin that still fits. It overpays on [1, 3, 4] "
           "for 6 and gives up on [2, 5] for 6.",
   "java": """import java.util.*;

class Solution {
    public int coinChange(int[] coins, int amount) {
        int[] cs = coins.clone();
        Arrays.sort(cs);
        int count = 0;
        for (int i = cs.length - 1; i >= 0 && amount > 0; i--) {
            count += amount / cs[i];
            amount %= cs[i];
        }
        return amount == 0 ? count : -1;
    }
}""",
 },
 "slow": {
   "note": naive_note("tries every coin as the last one for every amount"),
   "java": """class Solution {
    public int coinChange(int[] coins, int amount) {
        int r = fewest(coins, amount);
        return r == Integer.MAX_VALUE ? -1 : r;
    }

    private int fewest(int[] coins, int a) {
        if (a == 0) return 0;
        int best = Integer.MAX_VALUE;
        for (int c : coins) {
            if (c > a) continue;
            int sub = fewest(coins, a - c);
            if (sub != Integer.MAX_VALUE) best = Math.min(best, sub + 1);
        }
        return best;
    }
}""",
 },
}


MP_CASES = [([2, 3, -2, 4], True), ([-2, 0, -1], True), ([-2], False), ([0], False),
            ([-2, 3, -4], False), ([0, 2], False), ([-1, -1], False), ([2, -5, -2, -4, 3], False),
            ([-2, -3, 7], False), ([3, -1, 4], False), ([-4, -3, -2], False),
            *[(product_safe(n), False) for n in (10, 100, 1000)],
            (product_safe(20000), False), (product_safe(20000, zero_p=0.0005, big_p=0.001), False),
            ([-1] * 19999 + [2], False)]

M_PRODUCT = {
 "id": "maximum-product-subarray",
 "limits": {"nums.length": [1, 20000], "nums[i]": [-10, 10]},
 "story": {
   "title": "Gain Chain",
   "brief": "<p>The sail's sensors feed a chain of amplifier stages, and each stage "
            "multiplies the signal by its gain. Some gains are negative — they flip the "
            "phase — and a zero kills the signal outright.</p>"
            "<p>The engineers can tap the chain at any start and end point. Which contiguous "
            "run of stages gives the largest total gain, the product of its stage gains? A "
            "run must contain at least one stage.</p>",
   "directive": "Return the largest product of a contiguous non-empty subarray.",
   "reward": "The best tap runs through two phase-flipping stages; each flip alone would "
             "have looked fatal. The tracking sensors lock on with signal to spare."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, find a subarray that has the "
                "largest product, and return <em>the product</em>.</p>"
                "<p>The test cases are generated so that the answer, and the product of any "
                "subarray, fit in a <strong>32-bit</strong> integer.</p>",
   "examples": [
     {"input": "nums = [2,3,-2,4]", "output": "6", "explain": "[2,3] has the largest product 6."},
     {"input": "nums = [-2,0,-1]", "output": "0",
      "explain": "The result cannot be 2, because [-2,-1] is not a subarray."},
   ],
   "constraints": ["1 <= nums.length <= 2 * 10^4", "-10 <= nums[i] <= 10",
                   "The product of any subarray of nums is guaranteed to fit in a 32-bit integer."],
 },
 "starters": {
   "java": "class Solution {\n    public int maxProduct(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxProduct(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "maxProduct", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 40, "python": 3000}},
 "tests": [t({"nums": a}, max_product(a), vis) for a, vis in MP_CASES],
 "hints": [
   "With sums, Kadane keeps only the best sum ending here. Products break that: a very "
   "negative product can become the best one after a single negative number. Tracking only "
   "the maximum turns [-2, 3, -4] into 3 instead of 24.",
   "So keep both the largest and the smallest product of a subarray ending at the current "
   "position. A new element x either starts fresh, or extends the previous max, or "
   "extends the previous min (useful when x is negative).",
   "hi = lo = best = nums[0]; for x in nums[1:]: hi, lo = max(x, hi·x, lo·x), min(x, hi·x, "
   "lo·x) (compute both from the OLD values); best = max(best, hi). O(n) time, O(1) "
   "space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "dp-1d", "viz_input": {"mode": "product", "nums": [2, -5, -2, -4, 3]},
 "reference": {
   "java": """class Solution {
    public int maxProduct(int[] nums) {
        int best = nums[0], hi = nums[0], lo = nums[0];
        for (int i = 1; i < nums.length; i++) {
            int x = nums[i];
            int a = hi * x, b = lo * x;
            hi = Math.max(x, Math.max(a, b));
            lo = Math.min(x, Math.min(a, b));
            best = Math.max(best, hi);
        }
        return best;
    }
}""",
   "python": """class Solution:
    def maxProduct(self, nums):
        best = hi = lo = nums[0]
        for x in nums[1:]:
            hi, lo = max(x, hi * x, lo * x), min(x, hi * x, lo * x)
            best = max(best, hi)
        return best""",
 },
 "wrong": {
   "note": "Kadane on products with only a running maximum: after a negative number the "
           "best candidate (the most negative product) has been thrown away.",
   "java": """class Solution {
    public int maxProduct(int[] nums) {
        int best = nums[0], hi = nums[0];
        for (int i = 1; i < nums.length; i++) {
            hi = Math.max(nums[i], hi * nums[i]);
            best = Math.max(best, hi);
        }
        return best;
    }
}""",
 },
 "slow": {
   "note": "Correct, but multiplies out every subarray from every start: O(n²).",
   "java": """class Solution {
    public int maxProduct(int[] nums) {
        int best = nums[0];
        for (int i = 0; i < nums.length; i++) {
            int p = 1;
            for (int j = i; j < nums.length; j++) {
                p *= nums[j];
                if (p > best) best = p;
            }
        }
        return best;
    }
}""",
 },
}


WB_HARD = ("a" * 299 + "b", ["a" * k for k in range(1, 11)])
WB_CASES = [(("leetcode", ["leet", "code"]), True),
            (("applepenapple", ["apple", "pen"]), True),
            (("catsandog", ["cats", "dog", "sand", "and", "cat"]), True),
            (("cars", ["car", "ca", "rs"]), False), (("a", ["b"]), False), (("a", ["a"]), False),
            (("aaaaaaa", ["aaaa", "aaa"]), False), (("goalspecial", ["go", "goal", "goals", "special"]), False),
            (("bb", ["a", "b", "bbb", "bbbb"]), False),
            *[(wb_case("abc", k, 1, 6, p, br), False)
              for k, p, br in ((5, 4, True), (8, 10, False), (20, 30, True), (12, 25, False))],
            (wb_case(LOWER[:4], 1000, 1, 20, 22, True), False),
            (wb_case(LOWER[:4], 1000, 1, 20, 22, False), False),
            (WB_HARD, False),
            (("a" * 300, ["a" * k for k in range(2, 21, 2)] + ["b"]), False),
            (("ab" * 149 + "a", ["a", "b", "ab", "ba", "aba", "bab"]), False)]


def wb_fit(case):
    s, words = case
    assert len(s) <= 300 and len(words) <= 1000 and max(map(len, words)) <= 20
    return case


M_WORDBREAK = {
 "id": "word-break",
 "limits": {"s.length": [1, 300], "wordDict.length": [1, 1000]},
 "story": {
   "title": "Command Segmentation",
   "brief": "<p>Uplink bandwidth is precious, so commands to the probe are sent run "
            "together with no separators. The probe carries a dictionary of valid command "
            "words; a transmission is accepted only if it can be cut, start to end, into a "
            "sequence of dictionary words (the same word may appear more than once).</p>"
            "<p>Given the raw transmission and the dictionary, can it be segmented?</p>",
   "directive": "Return true if s can be segmented into dictionary words.",
   "reward": "One transmission in the test batch could not be cut. A single corrupted glyph "
             "— and a parser that grabbed the first word that fit would have accepted three "
             "transmissions that it should have rejected, and rejected one it should have "
             "accepted."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code> and a dictionary of strings "
                "<code>wordDict</code>, return <code>true</code> if <code>s</code> can be "
                "segmented into a space-separated sequence of one or more dictionary "
                "words.</p>"
                "<p><strong>Note</strong> that the same word in the dictionary may be reused "
                "multiple times in the segmentation.</p>",
   "examples": [
     {"input": 's = "leetcode", wordDict = ["leet","code"]', "output": "true",
      "explain": '"leetcode" can be segmented as "leet code".'},
     {"input": 's = "applepenapple", wordDict = ["apple","pen"]', "output": "true",
      "explain": '"applepenapple" can be segmented as "apple pen apple". Reusing a word is allowed.'},
     {"input": 's = "catsandog", wordDict = ["cats","dog","sand","and","cat"]', "output": "false",
      "explain": None},
   ],
   "constraints": ["1 <= s.length <= 300", "1 <= wordDict.length <= 1000",
                   "1 <= wordDict[i].length <= 20",
                   "s and wordDict[i] consist of only lowercase English letters.",
                   "All the strings of wordDict are unique."],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public boolean wordBreak(String s, List<String> wordDict) {\n        \n    }\n}",
   "python": "class Solution:\n    def wordBreak(self, s: str, wordDict: List[str]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "wordBreak", "args": ["s", "wordDict"],
           "arg_types": {"s": "string", "wordDict": "List<String>"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"s": s, "wordDict": w}, word_break(s, w), vis) for (s, w), vis in
           [(wb_fit(c), v) for c, v in WB_CASES]],
 "hints": [
   "Cutting off the first dictionary word that matches and moving on is not enough: "
   "\"cars\" with [\"car\", \"ca\", \"rs\"] needs \"ca\" + \"rs\", not \"car\" + \"s\". You "
   "have to be able to try every word that fits.",
   "Trying every split recursively is exponential (think \"aaaa…ab\"). But the only thing "
   "that matters after a cut is <em>where</em> you are: ok[i] = \"the first i characters can "
   "be segmented\". There are only n + 1 such positions.",
   "ok[0] = true. For i = 1..n: ok[i] = true if some word w ends at i (s[i - len(w):i] == "
   "w) with ok[i - len(w)] true. Return ok[n]. With a hash set and word lengths capped at "
   "20: O(n · 20 · 20) time, O(n) space.",
 ],
 "complexity": {"time": "O(n · L²), L = longest word", "space": "O(n + dictionary)"},
 "viz": "dp-1d", "viz_input": {"mode": "wordbreak", "s": "catsanddog",
                               "words": ["cat", "cats", "and", "sand", "dog"]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        Set<String> words = new HashSet<>(wordDict);
        int longest = 0;
        for (String w : wordDict) longest = Math.max(longest, w.length());
        boolean[] ok = new boolean[s.length() + 1];
        ok[0] = true;
        for (int i = 1; i <= s.length(); i++)
            for (int len = 1; len <= Math.min(longest, i) && !ok[i]; len++)
                if (ok[i - len] && words.contains(s.substring(i - len, i))) ok[i] = true;
        return ok[s.length()];
    }
}""",
   "python": """class Solution:
    def wordBreak(self, s, wordDict):
        ok = [True] + [False] * len(s)
        for i in range(1, len(s) + 1):
            for w in wordDict:
                if len(w) <= i and ok[i - len(w)] and s.startswith(w, i - len(w)):
                    ok[i] = True
                    break
        return ok[len(s)]""",
 },
 "wrong": {
   "note": "Greedy: at each position it takes the first dictionary word that matches and "
           "never reconsiders, so \"cars\" with [\"car\", \"ca\", \"rs\"] gets stuck at "
           "\"s\".",
   "java": """import java.util.*;

class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        int i = 0;
        while (i < s.length()) {
            boolean moved = false;
            for (String w : wordDict)
                if (s.startsWith(w, i)) {
                    i += w.length();
                    moved = true;
                    break;
                }
            if (!moved) return false;
        }
        return true;
    }
}""",
 },
 "slow": {
   "note": naive_note("tries every dictionary word at every cut"),
   "java": """import java.util.*;

class Solution {
    public boolean wordBreak(String s, List<String> wordDict) {
        return from(s, 0, wordDict);
    }

    private boolean from(String s, int i, List<String> words) {
        if (i == s.length()) return true;
        for (String w : words)
            if (s.startsWith(w, i) && from(s, i + w.length(), words)) return true;
        return false;
    }
}""",
 },
}


LIS_CASES = [([10, 9, 2, 5, 3, 7, 101, 18], True), ([0, 1, 0, 3, 2, 3], True),
             ([7, 7, 7, 7, 7, 7, 7], True), ([1], False), ([5, 4, 3, 2, 1], False),
             ([1, 3, 6, 7, 9, 4, 10, 5, 6], False), ([4, 10, 4, 3, 8, 9], False),
             ([3, 5, 6, 2, 5, 4, 19, 5, 6, 7, 12], False),
             *[([rng.randint(-10**4, 10**4) for _ in range(n)], False) for n in (10, 50, 300)],
             ([rng.randint(-10**4, 10**4) for _ in range(2500)], False),
             (list(range(-1250, 1250)), False),
             ([rng.randint(0, 20) for _ in range(2500)], False),
             (sorted(rng.sample(range(-10**4, 10**4), 2500), reverse=True), False)]

M_LIS = {
 "id": "longest-increasing-subsequence",
 "limits": {"nums.length": [1, 2500], "nums[i]": [-10000, 10000]},
 "story": {
   "title": "Rising Thrust",
   "brief": "<p>The test stand logs a thrust reading after every detonation. The readings "
            "jump about — vibration, sensor noise — but what the board wants to see is "
            "sustained acceleration: how many readings can be picked out, in their original "
            "order, so that each is strictly higher than the one before?</p>"
            "<p>The picked readings do not have to be next to each other in the log.</p>",
   "directive": "Return the length of the longest strictly increasing subsequence.",
   "reward": "Four hundred and twelve readings climb in order through the full-scale test. "
             "The longest unbroken climb in the raw log was only nine; the noise hides the "
             "trend, it does not erase it."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, return <em>the length of the "
                "longest <strong>strictly increasing subsequence</strong></em>.</p>"
                "<p>A subsequence is derived from the array by deleting some or no elements "
                "without changing the order of the remaining elements.</p>",
   "examples": [
     {"input": "nums = [10,9,2,5,3,7,101,18]", "output": "4",
      "explain": "The longest increasing subsequence is [2,3,7,101], so the length is 4."},
     {"input": "nums = [0,1,0,3,2,3]", "output": "4", "explain": None},
     {"input": "nums = [7,7,7,7,7,7,7]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 2500", "-10^4 <= nums[i] <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int lengthOfLIS(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def lengthOfLIS(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "lengthOfLIS", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [t({"nums": a}, lis(a), vis) for a, vis in LIS_CASES],
 "hints": [
   "A subsequence may skip elements, so the longest increasing <em>run</em> of neighbours "
   "is not the answer. Let L[i] = length of the longest increasing subsequence that ends "
   "exactly at index i.",
   "L[i] = 1 + max(L[j] for j < i with nums[j] < nums[i]), or 1 if there is none; the "
   "answer is max(L). That is O(n²) — fine for n = 2500. Trying every subset instead is "
   "exponential.",
   "O(n log n): keep tails[k] = the smallest possible last value of an increasing "
   "subsequence of length k + 1. For each x, binary-search the first tail >= x and replace "
   "it (or append x if every tail is smaller). The answer is len(tails).",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(n)"},
 "viz": "dp-1d", "viz_input": {"mode": "lis", "nums": [10, 9, 2, 5, 3, 7, 101, 18]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int lengthOfLIS(int[] nums) {
        int[] tails = new int[nums.length];
        int size = 0;
        for (int x : nums) {
            int lo = 0, hi = size;
            while (lo < hi) {
                int mid = (lo + hi) >>> 1;
                if (tails[mid] < x) lo = mid + 1;
                else hi = mid;
            }
            tails[lo] = x;
            if (lo == size) size++;
        }
        return size;
    }
}""",
   "python": """class Solution:
    def lengthOfLIS(self, nums):
        L = [1] * len(nums)
        for i in range(len(nums) - 1, -1, -1):
            for j in range(i + 1, len(nums)):
                if nums[i] < nums[j] and L[j] + 1 > L[i]:
                    L[i] = L[j] + 1
        return max(L)""",
 },
 "wrong": {
   "note": "Measures the longest run of increasing NEIGHBOURS — a subarray — instead of a "
           "subsequence that may skip elements.",
   "java": """class Solution {
    public int lengthOfLIS(int[] nums) {
        int best = 1, run = 1;
        for (int i = 1; i < nums.length; i++) {
            run = nums[i] > nums[i - 1] ? run + 1 : 1;
            best = Math.max(best, run);
        }
        return best;
    }
}""",
 },
 "slow": {
   "note": naive_note("decides take-or-skip for every element"),
   "java": """class Solution {
    public int lengthOfLIS(int[] nums) {
        return go(nums, 0, Integer.MIN_VALUE);
    }

    private int go(int[] nums, int i, long last) {
        if (i == nums.length) return 0;
        int skip = go(nums, i + 1, last);
        if (nums[i] > last) return Math.max(skip, 1 + go(nums, i + 1, nums[i]));
        return skip;
    }
}""",
 },
}


def greedy_buckets(nums):
    left = right = 0
    for x in sorted(nums, reverse=True):
        if left <= right:
            left += x
        else:
            right += x
    return left == right


def greedy_trap(n, hi):
    """A splittable array that biggest-first bucket filling fails to split."""
    while True:
        a = [rng.randint(1, hi) for _ in range(n)]
        if can_partition(a) and not greedy_buckets(a):
            return a


PART_CASES = [([1, 5, 11, 5], True), ([1, 2, 3, 5], True), ([1], False), ([2, 2], False),
              ([1, 2], False), ([3, 3, 3, 4, 5], False), ([1, 1, 1, 1, 2, 2, 2, 2], False),
              ([100] * 200, False), ([2] * 199 + [100], False), ([99] * 199 + [97], False),
              *[([rng.randint(1, 100) for _ in range(n)], False) for n in (5, 12, 40)],
              ([rng.randint(1, 100) for _ in range(200)], False),
              ([rng.choice([3, 6, 9]) for _ in range(198)] + [1, 2], False),
              ([1] + [2 * rng.randint(1, 50) for _ in range(199)], False),
              *[(greedy_trap(n, hi), False) for n, hi in ((6, 12), (10, 30), (25, 100), (60, 100))]]

M_PARTITION = {
 "id": "partition-equal-subset-sum",
 "limits": {"nums.length": [1, 200], "nums[i]": [1, 100]},
 "story": {
   "title": "Balanced Banks",
   "brief": "<p>The charges are not fired along the axis alone: they are split between two "
            "banks, port and starboard, and the two banks must deliver exactly equal total "
            "yield. Any imbalance and the sail starts to tumble.</p>"
            "<p>Given the yields of the charges, can they be divided into two groups with "
            "equal sums? Every charge must go into one bank or the other.</p>",
   "directive": "Return true if nums can be split into two subsets of equal sum.",
   "reward": "The thousand-charge manifest balances to the last unit. The probe is cleared "
             "for launch."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, return <code>true</code> <em>if "
                "you can partition the array into two subsets such that the sum of the "
                "elements in both subsets is equal or</em> <code>false</code> <em>otherwise</em>.</p>",
   "examples": [
     {"input": "nums = [1,5,11,5]", "output": "true",
      "explain": "The array can be partitioned as [1, 5, 5] and [11]."},
     {"input": "nums = [1,2,3,5]", "output": "false",
      "explain": "The array cannot be partitioned into equal sum subsets."},
   ],
   "constraints": ["1 <= nums.length <= 200", "1 <= nums[i] <= 100"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean canPartition(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def canPartition(self, nums: List[int]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "canPartition", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 5000}},
 "tests": [t({"nums": a}, can_partition(a), vis) for a, vis in PART_CASES],
 "hints": [
   "Two equal halves means one subset summing to exactly total / 2 (and an odd total is "
   "impossible). Filling two buckets greedily, biggest first, fails on cases like "
   "[3, 3, 3, 4, 5].",
   "So: is there a subset with sum target = total / 2? Each number is either in or out, "
   "but the only state that matters is the sum reached so far — at most target + 1 "
   "distinct values, not 2^n subsets.",
   "reach = {0} (or a boolean array of size target + 1, or a bitset). For each x: reach = "
   "reach ∪ {s + x for s in reach}; in an array, loop s from target down to x so each "
   "number is used once. Return target in reach. O(n · target) time, O(target) space.",
 ],
 "complexity": {"time": "O(n · sum)", "space": "O(sum)"},
 "viz": "dp-1d", "viz_input": {"mode": "partition", "nums": [1, 5, 11, 5]},
 "reference": {
   "java": """class Solution {
    public boolean canPartition(int[] nums) {
        int total = 0;
        for (int x : nums) total += x;
        if (total % 2 == 1) return false;
        int target = total / 2;
        boolean[] reach = new boolean[target + 1];
        reach[0] = true;
        for (int x : nums)
            for (int s = target; s >= x; s--)
                if (reach[s - x]) reach[s] = true;
        return reach[target];
    }
}""",
   "python": """class Solution:
    def canPartition(self, nums):
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        reach = {0}
        for x in nums:
            reach |= {s + x for s in reach if s + x <= target}
            if target in reach:
                return True
        return target in reach""",
 },
 "wrong": {
   "note": "Greedy two-bucket fill: sort descending and drop each number into the lighter "
           "bucket. [3, 3, 3, 4, 5] ends 8 vs 10 although 4 + 5 = 3 + 3 + 3.",
   "java": """import java.util.*;

class Solution {
    public boolean canPartition(int[] nums) {
        int[] a = nums.clone();
        Arrays.sort(a);
        int left = 0, right = 0;
        for (int i = a.length - 1; i >= 0; i--) {
            if (left <= right) left += a[i];
            else right += a[i];
        }
        return left == right;
    }
}""",
 },
 "slow": {
   "note": naive_note("decides in-or-out for every number"),
   "java": """class Solution {
    public boolean canPartition(int[] nums) {
        int total = 0;
        for (int x : nums) total += x;
        if (total % 2 == 1) return false;
        return pick(nums, 0, total / 2);
    }

    private boolean pick(int[] nums, int i, int left) {
        if (left == 0) return true;
        if (i == nums.length || left < 0) return false;
        return pick(nums, i + 1, left - nums[i]) || pick(nums, i + 1, left);
    }
}""",
 },
}


MISSIONS = [M_STAIRS, M_MINCOST, M_ROB, M_ROB2, M_LPS, M_PALCOUNT, M_DECODE, M_COINS,
            M_PRODUCT, M_WORDBREAK, M_LIS, M_PARTITION]

CINEMATIC = {
 "codename": "ACCELERATION",
 "title": "End of Chapter Thirteen",
 "text": "The probe leaves on a Tuesday.\n\n"
         "A thousand charges go off behind it in the order the optimiser chose, each one "
         "catching the sail at the instant it arrives. Not one is wasted; not one is late. "
         "When the last shock front passes, the probe is moving at a hundredth of the speed "
         "of light, and it is already too far away to see.\n\n"
         "For a while there is nothing to do but listen.\n\n"
         "Then, eleven years later, something comes the other way. It is not the fleet. It "
         "is not even a ship. It is a strip of something no thicker than nothing at all, "
         "drifting into the outer system at a lazy, almost polite speed — a sliver the "
         "instruments describe in two numbers instead of three.\n\n"
         "Where it touches Neptune's orbit, space begins to fold flat. Not to break; to fold. "
         "Ice, rock and light lie down into a single plane and spread there, every detail "
         "preserved, every thickness gone.\n\n"
         "The edge is moving inward."
}

if __name__ == "__main__":
    apply(13, MISSIONS, cinematic=CINEMATIC)
