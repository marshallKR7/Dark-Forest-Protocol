#!/usr/bin/env python3
"""Chapter 15 — THE GREAT RAVINE, all 8 missions (Greedy).

A greedy answer is only as good as the argument behind it, so every expected
output here comes from the greedy solver AND an exhaustive search that must
agree on random small inputs: every subarray, every jump sequence, every start,
every grouping, every subset of triplets, every set of cuts, every reading of '*'.

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import itertools
import random
import string
import sys
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(15)
LOWER = string.ascii_lowercase


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def kadane(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best


def kadane_brute(nums):
    return max(sum(nums[i:j]) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def can_jump(nums):
    reach = 0
    for i, x in enumerate(nums):
        if i > reach:
            return False
        reach = max(reach, i + x)
    return True


def can_jump_brute(nums):
    seen, q = {0}, deque([0])
    while q:
        i = q.popleft()
        for j in range(i + 1, min(len(nums), i + nums[i] + 1)):
            if j not in seen:
                seen.add(j)
                q.append(j)
    return len(nums) - 1 in seen


def min_jumps(nums):
    jumps, end, far = 0, 0, 0
    for i in range(len(nums) - 1):
        far = max(far, i + nums[i])
        if i == end:
            jumps += 1
            end = far
    return jumps


def min_jumps_brute(nums):
    n = len(nums)
    dp = [0] + [10**9] * (n - 1)
    for i in range(n):
        for j in range(i + 1, min(n, i + nums[i] + 1)):
            dp[j] = min(dp[j], dp[i] + 1)
    return dp[-1]


def gas_station(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    tank = start = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start, tank = i + 1, 0
    return start


def gas_brute(gas, cost):
    n = len(gas)
    ok = []
    for s in range(n):
        tank = 0
        for k in range(n):
            i = (s + k) % n
            tank += gas[i] - cost[i]
            if tank < 0:
                break
        else:
            ok.append(s)
    return ok


def straights(hand, k):
    if len(hand) % k:
        return False
    cnt = Counter(hand)
    for v in sorted(cnt):
        c = cnt[v]
        if c == 0:
            continue
        for w in range(v, v + k):
            if cnt[w] < c:
                return False
            cnt[w] -= c
    return True


def straights_brute(hand, k):
    if len(hand) % k:
        return False

    def go(rest):
        if not rest:
            return True
        lo = min(rest)
        for v in range(lo, lo + k):
            if v not in rest:
                return False
        nxt = list(rest)
        for v in range(lo, lo + k):
            nxt.remove(v)
        return go(nxt)

    return go(list(hand))


def merge_triplets(triplets, target):
    have = [False] * 3
    for tr in triplets:
        if all(tr[i] <= target[i] for i in range(3)):
            for i in range(3):
                have[i] |= tr[i] == target[i]
    return all(have)


def merge_triplets_brute(triplets, target):
    for r in range(1, len(triplets) + 1):
        for combo in itertools.combinations(triplets, r):
            if [max(c[i] for c in combo) for i in range(3)] == list(target):
                return True
    return False


def partition_labels(s):
    last = {c: i for i, c in enumerate(s)}
    out, start, end = [], 0, 0
    for i, c in enumerate(s):
        end = max(end, last[c])
        if i == end:
            out.append(end - start + 1)
            start = i + 1
    return out


def partition_labels_brute(s):
    best = None
    n = len(s)
    for mask in range(1 << (n - 1)):
        cuts = [i + 1 for i in range(n - 1) if mask >> i & 1]
        parts = [s[a:b] for a, b in zip([0] + cuts, cuts + [n])]
        letters = [set(p) for p in parts]
        if all(not (letters[i] & letters[j]) for i in range(len(parts)) for j in range(i + 1, len(parts))):
            if best is None or len(parts) > len(best):
                best = [len(p) for p in parts]
    return best


def valid_parens(s):
    lo = hi = 0
    for c in s:
        if c == "(":
            lo, hi = lo + 1, hi + 1
        elif c == ")":
            lo, hi = lo - 1, hi - 1
        else:
            lo, hi = lo - 1, hi + 1
        if hi < 0:
            return False
        lo = max(lo, 0)
    return lo == 0


def valid_parens_brute(s):
    stars = [i for i, c in enumerate(s) if c == "*"]
    for choice in itertools.product(["(", ")", ""], repeat=len(stars)):
        chars = list(s)
        for i, ch in zip(stars, choice):
            chars[i] = ch
        bal = 0
        for ch in "".join(chars):
            bal += 1 if ch == "(" else -1
            if bal < 0:
                break
        else:
            if bal == 0:
                return True
    return False


# ============================================================= generators

def rint_list(n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def jump_false(n, step):
    """All jumps of `step`, with a run of `step` zeros before the end: unreachable,
    and a search that tries every route explores exponentially many."""
    nums = [step] * (n - step - 1) + [0] * step + [1]
    return nums


def max_hop_greedy(nums):
    i = 0
    while i < len(nums) - 1:
        if nums[i] == 0:
            return False
        i += nums[i]
    return True


def jump_trap(n, hi):
    """Reachable, but always hopping the maximum lands on a dry depot."""
    while True:
        nums = jump_reachable(n, hi)
        if not max_hop_greedy(nums):
            return nums


def jump_reachable(n, hi):
    """Random jumps, patched in one pass so the end stays reachable (Jump Game II's promise):
    whenever the frontier would stop at a dry depot, that depot gets a non-zero jump."""
    nums = rint_list(n, 0, hi)
    reach = 0
    for i in range(n - 1):
        if reach == i and nums[i] == 0:
            nums[i] = rng.randint(1, hi)
        reach = max(reach, i + nums[i])
    assert can_jump(nums)
    return nums


def gas_case(n, hi, solvable):
    """Random stations; for a solvable case retry until exactly one start works."""
    while True:
        gas, cost = rint_list(n, 0, hi), rint_list(n, 0, hi)
        if not solvable:
            if sum(gas) < sum(cost):
                return gas, cost
            continue
        if sum(gas) >= sum(cost) and (n > 300 or len(gas_brute(gas, cost)) == 1):
            return gas, cost


def gas_big(n):
    """A big solvable case with a unique start: deficits everywhere except one long
    climb, built so the running tank is negative before the start and never after."""
    gas, cost = [], []
    s = rng.randrange(n // 4, 3 * n // 4)
    for i in range(n):
        g = rng.randint(0, 10000)
        gas.append(g)
        cost.append(min(10000, g + rng.randint(1, 3)))
    gas[s] = 10000
    cost[s] = 0
    total = sum(gas) - sum(cost)
    if total < 0:
        # Hand the shortfall back to the start's neighbourhood until total >= 0.
        i = s
        while total < 0:
            i = (i + 1) % n
            take = min(-total, cost[i])
            cost[i] -= take
            total += take
    return gas, cost


def hand_case(groups, k, spread, spoil):
    hand = []
    for _ in range(groups):
        base = rng.randint(0, spread)
        hand += list(range(base, base + k))
    rng.shuffle(hand)
    if spoil:
        hand[rng.randrange(len(hand))] += rng.choice([1, 2]) * (k + 3)
    return hand


def triplet_case(n, hi, reachable):
    target = [rng.randint(1, hi) for _ in range(3)]
    trips = [[rng.randint(1, hi) for _ in range(3)] for _ in range(n)]
    if reachable:
        for i in range(3):
            tr = [rng.randint(1, target[j]) for j in range(3)]
            tr[i] = target[i]
            trips[rng.randrange(n)] = tr
    return trips, target


def labels_case(groups, size):
    """Blocks of letters drawn from disjoint alphabets, so the answer has `groups` parts
    at least, then shuffled within each block."""
    letters = list(LOWER)
    rng.shuffle(letters)
    per = max(1, 26 // groups)
    out = []
    for g in range(groups):
        alpha = letters[(g * per) % 26:(g * per) % 26 + per] or letters[:1]
        out.append("".join(rng.choice(alpha) for _ in range(size)))
    return "".join(out)


def parens_case(n, p_star):
    return "".join("*" if rng.random() < p_star else rng.choice("()") for _ in range(n))


# ============================================================ self-checks

def _selfcheck():
    for _ in range(600):
        a = rint_list(rng.randint(1, 10), -9, 9)
        assert kadane(a) == kadane_brute(a)

        j = rint_list(rng.randint(1, 10), 0, 3)
        assert can_jump(j) == can_jump_brute(j)
        if can_jump(j):
            assert min_jumps(j) == min_jumps_brute(j)

        n = rng.randint(1, 8)
        g, c = rint_list(n, 0, 6), rint_list(n, 0, 6)
        starts = gas_brute(g, c)
        if len(starts) <= 1:
            assert gas_station(g, c) == (starts[0] if starts else -1), (g, c)

        k = rng.randint(1, 3)
        h = rint_list(rng.randint(1, 9), 0, 5)
        assert straights(h, k) == straights_brute(h, k), (h, k)

        trips = [[rng.randint(1, 4) for _ in range(3)] for _ in range(rng.randint(1, 6))]
        tg = [rng.randint(1, 4) for _ in range(3)]
        assert merge_triplets(trips, tg) == merge_triplets_brute(trips, tg)

        s = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 11)))
        assert partition_labels(s) == partition_labels_brute(s), s

        ps = parens_case(rng.randint(1, 9), 0.35)
        assert valid_parens(ps) == valid_parens_brute(ps), ps
    print("self-checks ok")


_selfcheck()


# ================================================================== missions

def naive_note(what):
    return f"Correct, but {what} with plain recursion — every route is explored again from " \
           f"scratch, exponentially many times."


def gas_unique_ok(gas, cost):
    """O(n): a start s works iff the running prefix before s is a strict global minimum
    (given total >= 0). LeetCode promises exactly one such start when the answer exists."""
    if sum(gas) < sum(cost):
        return True
    pref, best, where = 0, None, []
    for i in range(len(gas)):
        if best is None or pref < best:
            best, where = pref, [i]
        elif pref == best:
            where.append(i)
        pref += gas[i] - cost[i]
    return len(where) == 1


def gas_tests(cases):
    out = []
    for (g, c), vis in cases:
        assert gas_unique_ok(g, c), (g[:5], c[:5])
        out.append(t({"gas": g, "cost": c}, gas_station(g, c), vis))
    return out


M_KADANE = {
 "id": "maximum-subarray",
 "limits": {"nums.length": [1, 100000], "nums[i]": [-10000, 10000]},
 "story": {
   "title": "The Best Stretch",
   "brief": "<p>On the far moons the ration office keeps one number per day: the colony's "
            "net food balance — positive when the greenhouses outproduce the mouths, "
            "negative when they do not.</p>"
            "<p>The agronomists want to know which run of consecutive days was the best "
            "season, so they can copy whatever was done then. Find the contiguous stretch of "
            "days with the largest total balance. It must contain at least one day — even if "
            "every day was a loss.</p>",
   "directive": "Return the largest sum of a contiguous non-empty subarray.",
   "reward": "The best stretch began the day the colony stopped trying to save the worst "
             "greenhouse and started over from zero. The agronomists take the hint."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code>, find the subarray with the "
                "largest sum, and return <em>its sum</em>.</p>"
                "<p>A <strong>subarray</strong> is a contiguous non-empty sequence of elements "
                "within an array.</p>",
   "examples": [
     {"input": "nums = [-2,1,-3,4,-1,2,1,-5,4]", "output": "6",
      "explain": "The subarray [4,-1,2,1] has the largest sum 6."},
     {"input": "nums = [1]", "output": "1", "explain": "The subarray [1] has the largest sum 1."},
     {"input": "nums = [5,4,-1,7,8]", "output": "23",
      "explain": "The subarray [5,4,-1,7,8] has the largest sum 23."},
   ],
   "constraints": ["1 <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int maxSubArray(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxSubArray(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "maxSubArray", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"nums": a}, kadane(a), vis) for a, vis in [
     ([-2, 1, -3, 4, -1, 2, 1, -5, 4], True), ([1], True), ([5, 4, -1, 7, 8], True),
     ([-3], False), ([-2, -1], False), ([-5, -2, -7], False), ([0, -1, 0], False),
     ([3, -10, 4], False), ([-1, 3, -1, 3, -1], False),
     *[(rint_list(n, -100, 100), False) for n in (10, 100, 1000)],
     (rint_list(100000, -10000, 10000), False), (rint_list(100000, -10000, -1), False),
     ([10000] * 100000, False), ([rng.choice([-10000, 9999]) for _ in range(100000)], False)]],
 "hints": [
   "Checking every start and end is O(n²) — ten billion pairs at n = 10^5. Instead, sweep "
   "once and ask at each position: what is the best subarray that ends exactly here?",
   "The best subarray ending at i is either nums[i] alone or the best one ending at i - 1 "
   "extended by nums[i] — whichever is larger. A running sum that has gone negative can "
   "only hurt what follows, so it is dropped.",
   "cur = best = nums[0]; for x in nums[1:]: cur = max(x, cur + x); best = max(best, cur). "
   "Start from nums[0], not 0, or an all-negative array returns 0. O(n) time, O(1) space "
   "(Kadane's algorithm).",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "kadane", "nums": [-2, 1, -3, 4, -1, 2, 1, -5, 4]},
 "reference": {
   "java": """class Solution {
    public int maxSubArray(int[] nums) {
        int best = nums[0], cur = nums[0];
        for (int i = 1; i < nums.length; i++) {
            cur = Math.max(nums[i], cur + nums[i]);
            best = Math.max(best, cur);
        }
        return best;
    }
}""",
   "python": """class Solution:
    def maxSubArray(self, nums):
        best = cur = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best""",
 },
 "wrong": {
   "note": "Starts best and the running sum at 0 and resets to 0 on a loss, so an array of "
           "only losing days reports 0 — a subarray it never actually picked.",
   "java": """class Solution {
    public int maxSubArray(int[] nums) {
        int best = 0, cur = 0;
        for (int x : nums) {
            cur = Math.max(0, cur + x);
            best = Math.max(best, cur);
        }
        return best;
    }
}""",
 },
 "slow": {
   "note": "Correct, but sums every subarray from every start: O(n²).",
   "java": """class Solution {
    public int maxSubArray(int[] nums) {
        int best = Integer.MIN_VALUE;
        for (int i = 0; i < nums.length; i++) {
            int sum = 0;
            for (int j = i; j < nums.length; j++) {
                sum += nums[j];
                if (sum > best) best = sum;
            }
        }
        return best;
    }
}""",
 },
}

M_JUMP = {
 "id": "jump-game",
 "limits": {"nums.length": [1, 10000], "nums[i]": [0, 100000]},
 "story": {
   "title": "Supply Hops",
   "brief": "<p>A line of supply depots runs from the colony out to the last ice mine. A "
            "crawler refuelled at depot <code>i</code> can travel up to "
            "<code>nums[i]</code> depots further along — any distance from 1 to that "
            "maximum — before it must stop at a depot again. A depot with 0 is dry.</p>"
            "<p>Starting at depot 0, can the crawler reach the last depot?</p>",
   "directive": "Return true if you can reach the last index.",
   "reward": "The mine is reachable — but only by stopping short at a modest depot instead of "
             "leaping as far as possible into the dry stretch."
 },
 "spec": {
   "statement": "<p>You are given an integer array <code>nums</code>. You are initially "
                "positioned at the array's <strong>first index</strong>, and each element in "
                "the array represents your maximum jump length at that position.</p>"
                "<p>Return <code>true</code> <em>if you can reach the last index, or</em> "
                "<code>false</code> <em>otherwise</em>.</p>",
   "examples": [
     {"input": "nums = [2,3,1,1,4]", "output": "true",
      "explain": "Jump 1 step from index 0 to 1, then 3 steps to the last index."},
     {"input": "nums = [3,2,1,0,4]", "output": "false",
      "explain": "You will always arrive at index 3 no matter what. Its maximum jump length "
                 "is 0, which makes it impossible to reach the last index."},
   ],
   "constraints": ["1 <= nums.length <= 10^4", "0 <= nums[i] <= 10^5"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean canJump(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def canJump(self, nums: List[int]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "canJump", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"nums": a}, can_jump(a), vis) for a, vis in [
     ([2, 3, 1, 1, 4], True), ([3, 2, 1, 0, 4], True), ([0], False), ([0, 1], False),
     ([2, 5, 0, 0], False), ([1, 0, 1, 0], False), ([2, 0, 0], False), ([1, 2, 0, 1, 0, 3], False),
     *[(rint_list(n, 0, 3), False) for n in (10, 50, 300)],
     (jump_false(10000, 3), False), (jump_false(10000, 2), False),
     ([100000] + [0] * 9999, False), ([1] * 10000, False),
     *[(jump_trap(n, hi), False) for n, hi in ((8, 3), (40, 4), (1000, 5), (10000, 3))],
     ([rng.choice([0, 0, 1, 2, 5]) for _ in range(10000)], False)]],
 "hints": [
   "Always leaping as far as possible is tempting and wrong: [2, 5, 0, 0] lands on a dry "
   "depot. Trying every combination of hops is right but explodes.",
   "You never need to know HOW you reach a depot — only the farthest depot reachable so far. "
   "If the depot you are standing on is within that frontier, it can push the frontier out "
   "to i + nums[i].",
   "reach = 0; for i in 0..n-1: if i > reach return false; reach = max(reach, i + nums[i]). "
   "Return true. O(n) time, O(1) space. (Equivalently, walk backwards moving the goal to "
   "any index that can reach it.)",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "jump", "nums": [2, 5, 0, 0, 3, 0, 1]},
 "reference": {
   "java": """class Solution {
    public boolean canJump(int[] nums) {
        int reach = 0;
        for (int i = 0; i < nums.length; i++) {
            if (i > reach) return false;
            reach = Math.max(reach, i + nums[i]);
        }
        return true;
    }
}""",
   "python": """class Solution:
    def canJump(self, nums):
        goal = len(nums) - 1
        for i in range(len(nums) - 2, -1, -1):
            if i + nums[i] >= goal:
                goal = i
        return goal == 0""",
 },
 "wrong": {
   "note": "Always jumps the maximum distance from where it stands, so it can land on a "
           "dry depot that a shorter hop would have skipped past.",
   "java": """class Solution {
    public boolean canJump(int[] nums) {
        int i = 0;
        while (i < nums.length - 1) {
            if (nums[i] == 0) return false;
            i += nums[i];
        }
        return true;
    }
}""",
 },
 "slow": {
   "note": naive_note("tries every hop length from every depot"),
   "java": """class Solution {
    public boolean canJump(int[] nums) {
        return from(nums, 0);
    }

    private boolean from(int[] nums, int i) {
        if (i >= nums.length - 1) return true;
        for (int step = nums[i]; step >= 1; step--)
            if (from(nums, i + step)) return true;
        return false;
    }
}""",
 },
}

M_JUMP2 = {
 "id": "jump-game-ii",
 "limits": {"nums.length": [1, 10000], "nums[i]": [0, 1000]},
 "story": {
   "title": "Fewest Refuels",
   "brief": "<p>The crawler route to the mine is open, and now every stop costs: each "
            "refuel burns a filter the colony cannot replace. Same depots, same rule — from "
            "depot <code>i</code> the crawler can go anywhere up to <code>nums[i]</code> "
            "depots further.</p>"
            "<p>The last depot is always reachable. What is the smallest number of hops "
            "from depot 0 to the last depot?</p>",
   "directive": "Return the minimum number of jumps to reach the last index.",
   "reward": "Two filters fewer per run than the drivers' habit of always going as far as the "
             "tank allowed. Over a year that is a greenhouse's worth of air."
 },
 "spec": {
   "statement": "<p>You are given a <strong>0-indexed</strong> array of integers "
                "<code>nums</code> of length <code>n</code>. You are initially positioned at "
                "index 0.</p>"
                "<p>Each element <code>nums[i]</code> represents the maximum length of a "
                "forward jump from index <code>i</code>. In other words, if you are at index "
                "<code>i</code>, you can jump to any index <code>(i + j)</code> where "
                "<code>0 &lt;= j &lt;= nums[i]</code> and <code>i + j &lt; n</code>.</p>"
                "<p>Return <em>the minimum number of jumps to reach index</em> "
                "<code>n - 1</code>. The test cases are generated such that you can reach "
                "index <code>n - 1</code>.</p>",
   "examples": [
     {"input": "nums = [2,3,1,1,4]", "output": "2",
      "explain": "Jump 1 step from index 0 to 1, then 3 steps to the last index."},
     {"input": "nums = [2,3,0,1,4]", "output": "2", "explain": None},
   ],
   "constraints": ["1 <= nums.length <= 10^4", "0 <= nums[i] <= 1000",
                   "It's guaranteed that you can reach nums[n - 1]."],
 },
 "starters": {
   "java": "class Solution {\n    public int jump(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def jump(self, nums: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "jump", "args": ["nums"], "arg_types": {"nums": "int[]"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"nums": a}, min_jumps(a), vis) for a, vis in [
     ([2, 3, 1, 1, 4], True), ([2, 3, 0, 1, 4], True), ([0], False), ([1, 2], False),
     ([1, 1, 1, 1], False), ([3, 1, 4, 1, 1, 1, 1], False), ([4, 1, 1, 3, 1, 1, 1], False),
     ([2, 1, 3, 1, 1, 1], False),
     *[(jump_reachable(n, hi), False) for n, hi in ((10, 3), (60, 4), (500, 6))],
     (jump_reachable(10000, 3), False), ([1] * 10000, False), ([3] * 10000, False),
     ([1000] * 10000, False), ([2] * 9999 + [0], False)]],
 "hints": [
   "Jumping to the farthest index each time is not optimal: what matters is how far you can "
   "get from where you land. [2, 3, 1, 1, 4]: going to index 2 costs an extra hop.",
   "Think in BFS levels without a queue: all indices reachable with k hops form a "
   "contiguous window [l, r]. The next window ends at the farthest i + nums[i] over that "
   "window.",
   "jumps = end = far = 0; for i in 0..n-2: far = max(far, i + nums[i]); if i == end: jumps "
   "+= 1, end = far. Return jumps. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "jump2", "nums": [2, 3, 1, 1, 4, 2, 1]},
 "reference": {
   "java": """class Solution {
    public int jump(int[] nums) {
        int jumps = 0, end = 0, far = 0;
        for (int i = 0; i < nums.length - 1; i++) {
            far = Math.max(far, i + nums[i]);
            if (i == end) {
                jumps++;
                end = far;
            }
        }
        return jumps;
    }
}""",
   "python": """class Solution:
    def jump(self, nums):
        res, l, r = 0, 0, 0
        while r < len(nums) - 1:
            far = max(i + nums[i] for i in range(l, r + 1))
            l, r = r + 1, far
            res += 1
        return res""",
 },
 "wrong": {
   "note": "Greedy by distance: always jumps to the farthest index it can reach, instead of "
           "the index that lets it reach farthest next.",
   "java": """class Solution {
    public int jump(int[] nums) {
        int i = 0, jumps = 0;
        while (i < nums.length - 1) {
            if (nums[i] == 0) return -1;  // stranded on a dry depot
            i = Math.min(nums.length - 1, i + nums[i]);
            jumps++;
        }
        return jumps;
    }
}""",
 },
 "slow": {
   "note": naive_note("takes the minimum over every hop length from every depot"),
   "java": """class Solution {
    public int jump(int[] nums) {
        return from(nums, 0);
    }

    private int from(int[] nums, int i) {
        if (i >= nums.length - 1) return 0;
        int best = Integer.MAX_VALUE;
        for (int step = 1; step <= nums[i]; step++) {
            int sub = from(nums, i + step);
            if (sub != Integer.MAX_VALUE) best = Math.min(best, sub + 1);
        }
        return best;
    }
}""",
 },
}

GAS_BIG = gas_big(100000)


def gas_long_haul(surplus_stations, deficit, deficit_stations):
    """+1 at each of many stations, then a few stations that each cost `deficit`; rotated so
    the only valid start is the LAST index. Every earlier start drives on for thousands of
    stations before running dry, so checking each start separately is quadratic."""
    assert surplus_stations == deficit * deficit_stations
    gas = [1] * surplus_stations + [0] * deficit_stations
    cost = [0] * surplus_stations + [deficit] * deficit_stations
    return gas[1:] + gas[:1], cost[1:] + cost[:1]


GAS_LONG = gas_long_haul(99000, 9900, 10)

M_GAS = {
 "id": "gas-station",
 "limits": {"gas.length": [1, 100000], "gas[i]": [0, 10000], "cost[i]": [0, 10000]},
 "story": {
   "title": "The Ring Road",
   "brief": "<p>The colony's habitats sit on a ring road around the crater rim. Habitat "
            "<code>i</code> can give a crawler <code>gas[i]</code> units of oxygen, and the "
            "drive from habitat <code>i</code> to <code>i + 1</code> (wrapping around) burns "
            "<code>cost[i]</code>.</p>"
            "<p>A crawler with empty tanks must make a full loop, picking up oxygen at every "
            "habitat. From which habitat can it start and never run dry? There is at most "
            "one such habitat; if none works, answer <code>-1</code>.</p>",
   "directive": "Return the starting station index for a full circuit, or -1.",
   "reward": "The loop closes from exactly one habitat — the one just after the worst "
             "stretch of road. The patrol schedule is rewritten around it."
 },
 "spec": {
   "statement": "<p>There are <code>n</code> gas stations along a circular route, where the "
                "amount of gas at the <code>i<sup>th</sup></code> station is "
                "<code>gas[i]</code>.</p>"
                "<p>You have a car with an unlimited gas tank and it costs "
                "<code>cost[i]</code> of gas to travel from the <code>i<sup>th</sup></code> "
                "station to its next <code>(i + 1)<sup>th</sup></code> station. You begin the "
                "journey with an empty tank at one of the gas stations.</p>"
                "<p>Given two integer arrays <code>gas</code> and <code>cost</code>, return "
                "<em>the starting gas station's index if you can travel around the circuit "
                "once in the clockwise direction, otherwise return</em> <code>-1</code>. If "
                "there exists a solution, it is <strong>guaranteed</strong> to be "
                "<strong>unique</strong>.</p>",
   "examples": [
     {"input": "gas = [1,2,3,4,5], cost = [3,4,5,1,2]", "output": "3",
      "explain": "Start at station 3 with 4 units: 4 - 1 + 5 = 8 at station 4, 8 - 2 + 1 = 7 "
                 "at station 0, 7 - 3 + 2 = 6 at station 1, 6 - 4 + 3 = 5 at station 2, and "
                 "5 - 5 = 0 back at station 3. So 3 is the starting index."},
     {"input": "gas = [2,3,4], cost = [3,4,3]", "output": "-1",
      "explain": "There is not enough gas in total to travel around the circuit, whatever the start."},
   ],
   "constraints": ["n == gas.length == cost.length", "1 <= n <= 10^5", "0 <= gas[i], cost[i] <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public int canCompleteCircuit(int[] gas, int[] cost) {\n        \n    }\n}",
   "python": "class Solution:\n    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "canCompleteCircuit", "args": ["gas", "cost"],
           "arg_types": {"gas": "int[]", "cost": "int[]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": gas_tests([
     (([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]), True), (([2, 3, 4], [3, 4, 3]), True),
     (([5], [4]), False), (([4], [5]), False), (([5, 1, 2, 3, 4], [4, 4, 1, 5, 1]), False),
     (([3, 1, 1], [1, 2, 2]), False), (([1, 2, 3, 4], [2, 3, 2, 2]), False),
     *[(gas_case(n, 9, True), False) for n in (6, 12, 40)],
     *[(gas_case(n, 9, False), False) for n in (7, 30)],
     (GAS_BIG, False), (GAS_LONG, False), (gas_case(100000, 10000, False), False)]),
 "hints": [
   "Simulating a full loop from every start is O(n²). Two facts make one pass enough. "
   "First: if the total oxygen is less than the total cost, no start works.",
   "Second: if you start at s and first run dry while driving out of habitat i, then no "
   "habitat between s and i can be the start either — each of them would arrive at i with "
   "no more oxygen than you had. So the next candidate is i + 1.",
   "If sum(gas) < sum(cost) return -1. tank = start = 0; for i: tank += gas[i] - cost[i]; if "
   "tank < 0: start = i + 1, tank = 0. Return start. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "gas", "gas": [1, 2, 3, 4, 5], "cost": [3, 4, 5, 1, 2]},
 "reference": {
   "java": """class Solution {
    public int canCompleteCircuit(int[] gas, int[] cost) {
        int total = 0, tank = 0, start = 0;
        for (int i = 0; i < gas.length; i++) {
            int d = gas[i] - cost[i];
            total += d;
            tank += d;
            if (tank < 0) {
                start = i + 1;
                tank = 0;
            }
        }
        return total < 0 ? -1 : start;
    }
}""",
   "python": """class Solution:
    def canCompleteCircuit(self, gas, cost):
        if sum(gas) < sum(cost):
            return -1
        tank = start = 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:
                start, tank = i + 1, 0
        return start""",
 },
 "wrong": {
   "note": "Runs the reset-on-empty scan but never checks the totals, so it returns a start "
           "even when there is not enough oxygen on the whole ring.",
   "java": """class Solution {
    public int canCompleteCircuit(int[] gas, int[] cost) {
        int tank = 0, start = 0;
        for (int i = 0; i < gas.length; i++) {
            tank += gas[i] - cost[i];
            if (tank < 0) {
                start = i + 1;
                tank = 0;
            }
        }
        return start == gas.length ? -1 : start;
    }
}""",
 },
 "slow": {
   "note": "Correct, but simulates a full loop from every habitat: O(n²).",
   "java": """class Solution {
    public int canCompleteCircuit(int[] gas, int[] cost) {
        int n = gas.length;
        for (int s = 0; s < n; s++) {
            int tank = 0, k = 0;
            for (; k < n; k++) {
                int i = (s + k) % n;
                tank += gas[i] - cost[i];
                if (tank < 0) break;
            }
            if (k == n) return s;
        }
        return -1;
    }
}""",
 },
}

M_HAND = {
 "id": "hand-of-straights",
 "limits": {"hand.length": [1, 10000], "hand[i]": [0, 1000000000], "groupSize": [1, 10000]},
 "story": {
   "title": "Work Crews",
   "brief": "<p>The labour office sorts the colony's workers by certification level and "
            "builds crews out of them. Every crew must have exactly <code>groupSize</code> "
            "workers whose levels are consecutive — one at each level in a run like 4, 5, 6 "
            "— and every worker must be on exactly one crew.</p>"
            "<p>Given everyone's level, can the whole workforce be split into such crews?</p>",
   "directive": "Return true if hand can be rearranged into groups of groupSize consecutive cards.",
   "reward": "It splits — just. The lowest-certified worker anchors the first crew, as the "
             "lowest always must: nobody below them could ever start a run that includes them."
 },
 "spec": {
   "statement": "<p>Alice has some number of cards and she wants to rearrange the cards into "
                "groups so that each group is of size <code>groupSize</code>, and consists of "
                "<code>groupSize</code> consecutive cards.</p>"
                "<p>Given an integer array <code>hand</code> where <code>hand[i]</code> is the "
                "value written on the <code>i<sup>th</sup></code> card and an integer "
                "<code>groupSize</code>, return <code>true</code> if she can rearrange the "
                "cards, or <code>false</code> otherwise.</p>",
   "examples": [
     {"input": "hand = [1,2,3,6,2,3,4,7,8], groupSize = 3", "output": "true",
      "explain": "Alice's hand can be rearranged as [1,2,3],[2,3,4],[6,7,8]."},
     {"input": "hand = [1,2,3,4,5], groupSize = 4", "output": "false",
      "explain": "Alice's hand cannot be rearranged into groups of 4."},
   ],
   "constraints": ["1 <= hand.length <= 10^4", "0 <= hand[i] <= 10^9", "1 <= groupSize <= hand.length"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean isNStraightHand(int[] hand, int groupSize) {\n        \n    }\n}",
   "python": "class Solution:\n    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "isNStraightHand", "args": ["hand", "groupSize"],
           "arg_types": {"hand": "int[]", "groupSize": "int"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}},
 "tests": [t({"hand": h, "groupSize": k}, straights(h, k), vis) for (h, k), vis in [
     (([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), True), (([1, 2, 3, 4, 5], 4), True),
     (([1], 1), False), (([1, 1, 2, 3], 2), False), (([1, 1, 2, 2, 3, 3], 3), False),
     (([1, 2, 3, 3, 4, 4, 5, 6], 4), False), (([8, 10, 12], 3), False), (([5, 1], 2), False),
     (([1, 1, 2, 2, 3, 4], 3), False), (([2, 1], 2), False),
     *[((hand_case(g, k, 30, sp), k), False) for g, k, sp in ((3, 3, False), (6, 4, True), (20, 2, False))],
     ((hand_case(2500, 4, 10**9 - 10, False), 4), False),
     ((hand_case(8, 3, 10**9 - 10, False), 3), False), ((hand_case(40, 5, 10**6, False), 5), False),
     ((hand_case(300, 2, 10**9 - 10, False), 2), False),
     ((hand_case(2500, 4, 50, False), 4), False),
     ((hand_case(1000, 10, 200, True), 10), False),
     ((list(range(10000)), 10000), False)]],
 "hints": [
   "The smallest card in the hand can only be the START of a group — nothing smaller is "
   "left to precede it. So the group containing it is forced: smallest, smallest + 1, …, "
   "smallest + groupSize - 1.",
   "Count every value. Repeatedly take the smallest value that still has copies and use up "
   "one copy of each of the next groupSize values — counts matter: two 1s need two 2s.",
   "If n % groupSize != 0 return false. With a sorted map (or sorting the distinct values): "
   "for v in increasing order with c = count[v] > 0, every value v..v+groupSize-1 must have "
   "count >= c; subtract c from each. O(n log n).",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(n)"},
 "viz": "greedy", "viz_input": {"mode": "hand", "hand": [1, 2, 3, 6, 2, 3, 4, 7, 8], "k": 3},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean isNStraightHand(int[] hand, int groupSize) {
        if (hand.length % groupSize != 0) return false;
        TreeMap<Integer, Integer> count = new TreeMap<>();
        for (int h : hand) count.merge(h, 1, Integer::sum);
        while (!count.isEmpty()) {
            int first = count.firstKey(), c = count.get(first);
            for (int v = first; v < first + groupSize; v++) {
                Integer have = count.get(v);
                if (have == null || have < c) return false;
                if (have == c) count.remove(v);
                else count.put(v, have - c);
            }
        }
        return true;
    }
}""",
   "python": """from collections import Counter


class Solution:
    def isNStraightHand(self, hand, groupSize):
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for v in sorted(count):
            c = count[v]
            if c:
                for w in range(v, v + groupSize):
                    if count[w] < c:
                        return False
                    count[w] -= c
        return True""",
 },
 "wrong": {
   "note": "Counts correctly but starts groups in HashMap iteration order instead of from the "
           "smallest remaining card — fine for small numbers (they happen to come out sorted), "
           "wrong once the card values are large.",
   "java": """import java.util.*;

class Solution {
    public boolean isNStraightHand(int[] hand, int groupSize) {
        if (hand.length % groupSize != 0) return false;
        Map<Integer, Integer> count = new HashMap<>();
        for (int h : hand) count.merge(h, 1, Integer::sum);
        for (int v : new ArrayList<>(count.keySet())) {
            int c = count.get(v);
            if (c == 0) continue;
            for (int w = v; w < v + groupSize; w++) {
                int have = count.getOrDefault(w, 0);
                if (have < c) return false;
                count.put(w, have - c);
            }
        }
        return true;
    }
}""",
 },
}

MT_EX1 = ([[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5])

M_TRIPLETS = {
 "id": "merge-triplets-to-form-target-triplet",
 "limits": {"triplets.length": [1, 100000], "triplets[i]": [1, 1000], "target[i]": [1, 1000]},
 "story": {
   "title": "Salvage",
   "brief": "<p>The salvage crews bring back life-support modules, each rated on three "
            "axes: air, water, power. Two modules can be fused into one whose rating on each "
            "axis is the better of the two — and fusing can be repeated as often as "
            "needed.</p>"
            "<p>The new shelter needs a module rated <em>exactly</em> <code>target</code>: "
            "not less on any axis, and not more either — an oversized power core would burn "
            "the shelter down. Can some set of salvaged modules be fused into exactly that "
            "rating?</p>",
   "directive": "Return true if target can be obtained by merging triplets.",
   "reward": "Three modules fuse into the exact rating. The crews learn to leave behind any "
             "module that overshoots on even one axis — no fusion can ever bring it back down."
 },
 "spec": {
   "statement": "<p>A <strong>triplet</strong> is an array of three integers. You are given a "
                "2D integer array <code>triplets</code>, where <code>triplets[i] = [a<sub>i</sub>, "
                "b<sub>i</sub>, c<sub>i</sub>]</code> describes the <code>i<sup>th</sup></code> "
                "triplet. You are also given an integer array <code>target = [x, y, z]</code> "
                "that describes the triplet you want to obtain.</p>"
                "<p>To obtain <code>target</code>, you may apply the following operation on "
                "<code>triplets</code> any number of times (possibly zero): choose two indices "
                "<code>i</code> and <code>j</code> (<code>i != j</code>) and update "
                "<code>triplets[j]</code> to become <code>[max(a<sub>i</sub>, a<sub>j</sub>), "
                "max(b<sub>i</sub>, b<sub>j</sub>), max(c<sub>i</sub>, c<sub>j</sub>)]</code>.</p>"
                "<p>Return <code>true</code> <em>if it is possible to obtain the</em> "
                "<code>target</code> <em>triplet</em> <code>[x, y, z]</code> <em>as an element "
                "of</em> <code>triplets</code><em>, or</em> <code>false</code> <em>otherwise</em>.</p>",
   "examples": [
     {"input": "triplets = [[2,5,3],[1,8,4],[1,7,5]], target = [2,7,5]", "output": "true",
      "explain": "Merge the first and last triplets: [max(2,1), max(5,7), max(3,5)] = [2,7,5]."},
     {"input": "triplets = [[3,4,5],[4,5,6]], target = [3,2,5]", "output": "false",
      "explain": "It is impossible to have [3,2,5] as an element because there is no 2 in any "
                 "triplet."},
     {"input": "triplets = [[2,5,3],[2,3,4],[1,2,5],[5,2,3]], target = [5,5,5]", "output": "true",
      "explain": "Merge the first and third triplets, then that result with the fourth: [5,5,5]."},
   ],
   "constraints": ["1 <= triplets.length <= 10^5", "triplets[i].length == target.length == 3",
                   "1 <= a_i, b_i, c_i, x, y, z <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean mergeTriplets(int[][] triplets, int[] target) {\n        \n    }\n}",
   "python": "class Solution:\n    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "mergeTriplets", "args": ["triplets", "target"],
           "arg_types": {"triplets": "int[][]", "target": "int[]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}},
 "tests": [t({"triplets": tr, "target": tg}, merge_triplets(tr, tg), vis) for (tr, tg), vis in [
     (MT_EX1, True), (([[3, 4, 5], [4, 5, 6]], [3, 2, 5]), True),
     (([[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], [5, 5, 5]), True),
     (([[5, 9, 1], [1, 1, 5], [1, 5, 1]], [5, 5, 5]), False), (([[1, 1, 1]], [1, 1, 1]), False),
     (([[1, 1, 1]], [1, 1, 2]), False), (([[1, 3, 1], [3, 1, 1]], [3, 3, 1]), False),
     (([[2, 2, 2], [3, 3, 3]], [2, 3, 2]), False),
     *[(triplet_case(n, hi, r), False) for n, hi, r in ((5, 5, True), (12, 6, False), (50, 20, True))],
     (triplet_case(100000, 1000, True), False), (triplet_case(100000, 1000, False), False),
     (triplet_case(100000, 10, False), False)]],
 "hints": [
   "Merging only ever raises values. So a triplet that is bigger than the target in ANY "
   "position can never be used — once merged in, that position is too big forever.",
   "Every other triplet (all three values <= target) is safe to merge in: it cannot push "
   "anything past the target. Merge all of them and check whether each position reaches its "
   "target value exactly.",
   "found = [false, false, false]; for each triplet t with t[i] <= target[i] for all i: for "
   "i in 0..2: if t[i] == target[i], found[i] = true. Return all(found). O(n) time, O(1) "
   "space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "triplets", "triplets": [[2, 5, 3], [1, 8, 4], [1, 7, 5], [2, 7, 2]],
                                "target": [2, 7, 5]},
 "reference": {
   "java": """class Solution {
    public boolean mergeTriplets(int[][] triplets, int[] target) {
        boolean x = false, y = false, z = false;
        for (int[] t : triplets) {
            if (t[0] > target[0] || t[1] > target[1] || t[2] > target[2]) continue;
            x |= t[0] == target[0];
            y |= t[1] == target[1];
            z |= t[2] == target[2];
        }
        return x && y && z;
    }
}""",
   "python": """class Solution:
    def mergeTriplets(self, triplets, target):
        good = set()
        for t in triplets:
            if t[0] > target[0] or t[1] > target[1] or t[2] > target[2]:
                continue
            for i in range(3):
                if t[i] == target[i]:
                    good.add(i)
        return len(good) == 3""",
 },
 "wrong": {
   "note": "Looks for a triplet matching the target in each position but never discards "
           "triplets that overshoot elsewhere — merging one of those would ruin the result.",
   "java": """class Solution {
    public boolean mergeTriplets(int[][] triplets, int[] target) {
        boolean x = false, y = false, z = false;
        for (int[] t : triplets) {
            x |= t[0] == target[0];
            y |= t[1] == target[1];
            z |= t[2] == target[2];
        }
        return x && y && z;
    }
}""",
 },
}

PL_EX1 = "ababcbacadefegdehijhklij"

M_LABELS = {
 "id": "partition-labels",
 "limits": {"s.length": [1, 500]},
 "story": {
   "title": "Quarantine Zones",
   "brief": "<p>Fever has broken out in the habitat corridor. The habitats are numbered "
            "along the corridor, and each is tagged with the family that lives there — "
            "one letter per family; a family may own habitats anywhere along the line.</p>"
            "<p>Medical wants the corridor cut into as many sealed zones as possible, each "
            "a contiguous run of habitats, so that every family is entirely inside one zone. "
            "Return the sizes of the zones, in order.</p>",
   "directive": "Return the sizes of the parts after splitting s into as many parts as possible.",
   "reward": "Three zones in the test corridor, eleven in the real one. Nobody has to leave "
             "their family to be safe."
 },
 "spec": {
   "statement": "<p>You are given a string <code>s</code>. We want to partition the string "
                "into as many parts as possible so that each letter appears in at most one "
                "part. For example, the string <code>\"ababcc\"</code> can be partitioned into "
                "<code>[\"abab\", \"cc\"]</code>, but partitions such as <code>[\"aba\", "
                "\"bcc\"]</code> or <code>[\"ab\", \"ab\", \"cc\"]</code> are invalid.</p>"
                "<p>Note that the partition is done so that after concatenating all the parts "
                "in order, the resultant string should be <code>s</code>.</p>"
                "<p>Return <em>a list of integers representing the size of these parts</em>.</p>",
   "examples": [
     {"input": 's = "ababcbacadefegdehijhklij"', "output": "[9,7,8]",
      "explain": 'The partition is "ababcbaca", "defegde", "hijhklij". A partition like '
                 '"ababcbacadefegde", "hijhklij" is incorrect, because it splits s into fewer parts.'},
     {"input": 's = "eccbbbbdec"', "output": "[10]", "explain": None},
   ],
   "constraints": ["1 <= s.length <= 500", "s consists of lowercase English letters."],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<Integer> partitionLabels(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def partitionLabels(self, s: str) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "partitionLabels", "args": ["s"], "arg_types": {"s": "string"},
           "compare": "exact"},
 "tests": [t({"s": s}, partition_labels(s), vis) for s, vis in [
     (PL_EX1, True), ("eccbbbbdec", True), ("a", False), ("abc", False), ("abca", False),
     ("caedbdedda", False), ("aaabbbccc", False), ("abab", False), ("qiejxqfnqceocmy", False),
     *[(labels_case(g, sz), False) for g, sz in ((3, 6), (6, 10), (10, 30), (13, 38))],
     ("".join(rng.choice(LOWER) for _ in range(500)), False),
     ("".join(rng.choice("ab") for _ in range(250)) + "".join(rng.choice("cd") for _ in range(250)), False)]],
 "hints": [
   "Cutting the moment you reach the last occurrence of the CURRENT letter is too early: "
   "another letter already in this part may appear again further on.",
   "First record the last index of every letter. Then sweep, keeping end = the farthest last "
   "index of any letter seen in the current part. The part can close only when i reaches "
   "end.",
   "last = {c: i}; start = end = 0; for i, c: end = max(end, last[c]); if i == end: record "
   "end - start + 1, start = i + 1. O(n) time, O(1) extra space (26 letters).",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "labels", "s": "ababcbacadefegde"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<Integer> partitionLabels(String s) {
        int[] last = new int[26];
        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
        List<Integer> out = new ArrayList<>();
        int start = 0, end = 0;
        for (int i = 0; i < s.length(); i++) {
            end = Math.max(end, last[s.charAt(i) - 'a']);
            if (i == end) {
                out.add(end - start + 1);
                start = i + 1;
            }
        }
        return out;
    }
}""",
   "python": """class Solution:
    def partitionLabels(self, s):
        last = {c: i for i, c in enumerate(s)}
        out, start, end = [], 0, 0
        for i, c in enumerate(s):
            end = max(end, last[c])
            if i == end:
                out.append(end - start + 1)
                start = i + 1
        return out""",
 },
 "wrong": {
   "note": "Closes a part as soon as the current letter has no later copy, ignoring other "
           "letters in the same part that still reappear further along.",
   "java": """import java.util.*;

class Solution {
    public List<Integer> partitionLabels(String s) {
        int[] last = new int[26];
        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
        List<Integer> out = new ArrayList<>();
        int start = 0;
        for (int i = 0; i < s.length(); i++) {
            if (i == last[s.charAt(i) - 'a']) {
                out.add(i - start + 1);
                start = i + 1;
            }
        }
        if (start < s.length()) out.add(s.length() - start);
        return out;
    }
}""",
 },
}

M_PARENS = {
 "id": "valid-parenthesis-string",
 "limits": {"s.length": [1, 100]},
 "story": {
   "title": "The Airlock Log",
   "brief": "<p>The main airlock's log records <code>'('</code> when someone goes out onto "
            "the surface and <code>')'</code> when someone comes back in. Radiation has "
            "corrupted some entries into <code>'*'</code> — each one was an exit, an "
            "entry, or nothing at all.</p>"
            "<p>A log is consistent if nobody ever comes back in who was not out, and "
            "everyone who went out came back. Could the corrupted log be consistent under "
            "some reading of its <code>'*'</code>s?</p>",
   "directive": "Return true if s can be a valid parentheses string with '*' as '(', ')' or empty.",
   "reward": "The log is consistent. Everyone who went out came back — which is the first good "
             "news the colony has had in a month."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code> containing only three types of characters: "
                "<code>'('</code>, <code>')'</code> and <code>'*'</code>, return "
                "<code>true</code> <em>if</em> <code>s</code> <em>is <strong>valid</strong></em>.</p>"
                "<p>The following rules define a <strong>valid</strong> string:</p>"
                "<ul><li>Any left parenthesis <code>'('</code> must have a corresponding right "
                "parenthesis <code>')'</code>.</li>"
                "<li>Any right parenthesis <code>')'</code> must have a corresponding left "
                "parenthesis <code>'('</code>.</li>"
                "<li>Left parenthesis <code>'('</code> must go before the corresponding right "
                "parenthesis <code>')'</code>.</li>"
                "<li><code>'*'</code> could be treated as a single right parenthesis "
                "<code>')'</code> or a single left parenthesis <code>'('</code> or an empty "
                "string <code>\"\"</code>.</li></ul>",
   "examples": [
     {"input": 's = "()"', "output": "true", "explain": None},
     {"input": 's = "(*)"', "output": "true", "explain": None},
     {"input": 's = "(*))"', "output": "true", "explain": None},
   ],
   "constraints": ["1 <= s.length <= 100", "s[i] is '(', ')' or '*'."],
 },
 "starters": {
   "java": "class Solution {\n    public boolean checkValidString(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def checkValidString(self, s: str) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "checkValidString", "args": ["s"], "arg_types": {"s": "string"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": [t({"s": s}, valid_parens(s), vis) for s, vis in [
     ("()", True), ("(*)", True), ("(*))", True), ("((*", False), ("*", False), (")(", False),
     ("(", False), ("**))", False), ("(*()", False), ("*(", False), ("(((((*)))**", False),
     ("(())((())()()(*)(*()(())())())()()((()())((()))(*", False),
     *[(parens_case(n, p), False) for n, p in ((10, 0.3), (30, 0.4), (100, 0.2), (100, 0.5))],
     ("*" * 60 + "(" * 40, False), ("(" * 50 + "*" * 50, False), ("*" * 100, False),
     ("(" * 34 + "*" * 33 + ")" * 33, False)]],
 "hints": [
   "Trying all three readings of every '*' is 3^k. Checking only that ')' never outnumbers "
   "'(' plus '*' from the left is not enough either: \"((*\" passes that test but has an "
   "unmatched '('.",
   "Track the RANGE of possible open counts after each character: lo (treat stars as ')' "
   "where possible) and hi (treat them as '('). '(' raises both, ')' lowers both, '*' "
   "lowers lo and raises hi.",
   "If hi drops below 0, too many ')' — return false. Clamp lo at 0 (a negative count is "
   "never a real option). At the end the string is valid iff lo == 0. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "greedy", "viz_input": {"mode": "parens", "s": "(*))(*"},
 "reference": {
   "java": """class Solution {
    public boolean checkValidString(String s) {
        int lo = 0, hi = 0;
        for (char c : s.toCharArray()) {
            if (c == '(') { lo++; hi++; }
            else if (c == ')') { lo--; hi--; }
            else { lo--; hi++; }
            if (hi < 0) return false;
            if (lo < 0) lo = 0;
        }
        return lo == 0;
    }
}""",
   "python": """class Solution:
    def checkValidString(self, s):
        lo = hi = 0
        for c in s:
            if c == "(":
                lo, hi = lo + 1, hi + 1
            elif c == ")":
                lo, hi = lo - 1, hi - 1
            else:
                lo, hi = lo - 1, hi + 1
            if hi < 0:
                return False
            lo = max(lo, 0)
        return lo == 0""",
 },
 "wrong": {
   "note": "Only checks from the left that ')' never outnumbers '(' plus '*' — so leftover "
           "unmatched '(' at the end, as in \"((*\", go unnoticed.",
   "java": """class Solution {
    public boolean checkValidString(String s) {
        int open = 0;
        for (char c : s.toCharArray()) {
            if (c == ')') open--;
            else open++;
            if (open < 0) return false;
        }
        return true;
    }
}""",
 },
 "slow": {
   "note": naive_note("reads every '*' as '(', ')' and empty in turn"),
   "java": """class Solution {
    public boolean checkValidString(String s) {
        return go(s, 0, 0);
    }

    private boolean go(String s, int i, int open) {
        if (open < 0) return false;
        if (i == s.length()) return open == 0;
        char c = s.charAt(i);
        if (c == '(') return go(s, i + 1, open + 1);
        if (c == ')') return go(s, i + 1, open - 1);
        return go(s, i + 1, open + 1) || go(s, i + 1, open - 1) || go(s, i + 1, open);
    }
}""",
 },
}


MISSIONS = [M_KADANE, M_JUMP, M_JUMP2, M_GAS, M_HAND, M_TRIPLETS, M_LABELS, M_PARENS]

CINEMATIC = {
 "codename": "THE GREAT RAVINE",
 "title": "End of Chapter Fifteen",
 "text": "It takes eleven years, and the colony survives them.\n\n"
         "Not by planning everything — there was never enough information for that — but by "
         "making each choice as well as it could be made with what was known that day, and "
         "then living with it. Most of those choices turned out to be right. The ones that "
         "did not were survivable.\n\n"
         "In the twelfth year, a radio astronomer on the far moon finds the old Red Coast "
         "papers in the archive the light-speed ship left behind, and reads about the first "
         "time anyone spoke to the stars: a transmission bounced off the Sun, using it as an "
         "amplifier.\n\n"
         "The Sun is a painting now. But there are other stars, and the nearest still "
         "standing has a band of its own — one that opens and closes in windows that "
         "overlap and drift.\n\n"
         "There is a message to send. There are many messages. And there is only so much "
         "time in each window."
}

if __name__ == "__main__":
    apply(15, MISSIONS, cinematic=CINEMATIC)
