#!/usr/bin/env python3
"""Chapter 8 — DETERRENCE, all 7 missions (Heap / Priority Queue).

Every expected output comes from a simulator that is first cross-checked against
an independent brute force (re-sorting, linear scans) on random small inputs.
"""
import bisect
import heapq
import random
import sys
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(8)


# ----------------------------------------------------------- simulators

def kth_stream(k, nums, adds):
    h = list(nums)
    heapq.heapify(h)
    while len(h) > k:
        heapq.heappop(h)
    out = []
    for v in adds:
        heapq.heappush(h, v)
        if len(h) > k:
            heapq.heappop(h)
        out.append(h[0])
    return out


def kth_stream_brute(k, nums, adds):
    a, out = list(nums), []
    for v in adds:
        a.append(v)
        out.append(sorted(a, reverse=True)[k - 1])
    return out


def last_stone(stones):
    h = [-s for s in stones]
    heapq.heapify(h)
    while len(h) > 1:
        y, x = -heapq.heappop(h), -heapq.heappop(h)
        if y != x:
            heapq.heappush(h, -(y - x))
    return -h[0] if h else 0


def last_stone_brute(stones):
    a = list(stones)
    while len(a) > 1:
        a.sort()
        y, x = a.pop(), a.pop()
        if y != x:
            a.append(y - x)
    return a[0] if a else 0


def dist(p):
    return p[0] * p[0] + p[1] * p[1]


def k_closest(points, k):
    return [list(p) for p in sorted(points, key=dist)[:k]]


def kth_largest(nums, k):
    return sorted(nums)[-k]


def least_interval(tasks, n):
    c = Counter(tasks).values()
    m = max(c)
    return max(len(tasks), (m - 1) * (n + 1) + sum(1 for x in c if x == m))


def least_interval_sim(tasks, n):
    """Greedy cycle-by-cycle: run the most frequent task that is off cooldown."""
    heap = [-x for x in Counter(tasks).values()]
    heapq.heapify(heap)
    cool, t = deque(), 0
    while heap or cool:
        t += 1
        if heap:
            left = heapq.heappop(heap) + 1
            if left:
                cool.append((t + n, left))
        if cool and cool[0][0] == t:
            heapq.heappush(heap, cool.popleft()[1])
    return t


def twitter_brute(ops, args):
    """One global list of (user, tweet); a feed scans it newest-first."""
    posts, follows, out = [], {}, []
    for op, a in zip(ops, args):
        if op == "postTweet":
            posts.append((a[0], a[1]))
            out.append(None)
        elif op == "getNewsFeed":
            u, feed = a[0], []
            for who, tid in reversed(posts):
                if who == u or who in follows.get(u, ()):
                    feed.append(tid)
                    if len(feed) == 10:
                        break
            out.append(feed)
        elif op == "follow":
            follows.setdefault(a[0], set()).add(a[1])
            out.append(None)
        elif op == "unfollow":
            follows.get(a[0], set()).discard(a[1])
            out.append(None)
        else:
            out.append(None)
    return out


def twitter_merge(ops, args):
    """Per-user timelines merged with a heap — the intended solution."""
    tweets, follows, out, clock = {}, {}, [], 0
    for op, a in zip(ops, args):
        if op == "postTweet":
            tweets.setdefault(a[0], []).append((clock, a[1]))
            clock += 1
            out.append(None)
        elif op == "getNewsFeed":
            users = {a[0]} | follows.get(a[0], set())
            heap = []
            for u in users:
                t = tweets.get(u)
                if t:
                    heap.append((-t[-1][0], u, len(t) - 1))
            heapq.heapify(heap)
            feed = []
            while heap and len(feed) < 10:
                _, u, i = heapq.heappop(heap)
                feed.append(tweets[u][i][1])
                if i:
                    heapq.heappush(heap, (-tweets[u][i - 1][0], u, i - 1))
            out.append(feed)
        elif op == "follow":
            follows.setdefault(a[0], set()).add(a[1])
            out.append(None)
        elif op == "unfollow":
            follows.get(a[0], set()).discard(a[1])
            out.append(None)
        else:
            out.append(None)
    return out


def median_sim(ops, args):
    a, out = [], []
    for op, x in zip(ops, args):
        if op == "addNum":
            bisect.insort(a, x[0])
            out.append(None)
        elif op == "findMedian":
            n = len(a)
            out.append(float(a[n // 2]) if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2)
        else:
            out.append(None)
    return out


def median_brute(ops, args):
    a, out = [], []
    for op, x in zip(ops, args):
        if op == "addNum":
            a.append(x[0])
            out.append(None)
        elif op == "findMedian":
            s = sorted(a)
            n = len(s)
            out.append(float(s[(n - 1) // 2] + s[n // 2]) / 2)
        else:
            out.append(None)
    return out


# ----------------------------------------------------------- generators

def twitter_case(n_ops, users, p_post=0.35, p_feed=0.35, p_follow=0.2):
    ids = list(range(10001))
    rng.shuffle(ids)
    ops, args = ["Twitter"], [[]]
    for _ in range(n_ops):
        r, u = rng.random(), rng.randint(1, users)
        v = None
        if users > 1:                     # someone other than u: a user cannot follow themselves
            v = rng.randint(1, users - 1)
            v += v >= u
        if r < p_post and ids:
            ops.append("postTweet")
            args.append([u, ids.pop()])
        elif r < p_post + p_feed or v is None:
            ops.append("getNewsFeed")
            args.append([u])
        elif r < p_post + p_feed + p_follow:
            ops.append("follow")
            args.append([u, v])
        else:
            ops.append("unfollow")
            args.append([u, v])
    return ops, args


def med_ops(values, find_every=1, finds_after=0):
    ops, args = ["MedianFinder"], [[]]
    for i, v in enumerate(values):
        ops.append("addNum")
        args.append([v])
        if find_every and i % find_every == 0:
            ops.append("findMedian")
            args.append([])
    for _ in range(finds_after):
        ops.append("findMedian")
        args.append([])
    return ops, args


# ----------------------------------------------------------- cross-checks

for _ in range(300):
    nums = [rng.randint(-9, 9) for _ in range(rng.randint(0, 8))]
    k = rng.randint(1, len(nums) + 1)
    adds = [rng.randint(-9, 9) for _ in range(rng.randint(1, 8))]
    assert kth_stream(k, nums, adds) == kth_stream_brute(k, nums, adds)
    st = [rng.randint(1, 9) for _ in range(rng.randint(1, 8))]
    assert last_stone(st) == last_stone_brute(st), st
    tasks = [chr(65 + rng.randint(0, 4)) for _ in range(rng.randint(1, 12))]
    n = rng.randint(0, 4)
    assert least_interval(tasks, n) == least_interval_sim(tasks, n), (tasks, n)
    o, a = twitter_case(rng.randint(5, 60), rng.randint(1, 4))
    assert twitter_brute(o, a) == twitter_merge(o, a)
    o, a = med_ops([rng.randint(-9, 9) for _ in range(rng.randint(1, 9))])
    assert median_sim(o, a) == median_brute(o, a)


# ----------------------------------------------------------- test builders

def kth_case(k, nums, adds, vis=False):
    return {"ops": ["KthLargest"] + ["add"] * len(adds),
            "args": [[k, nums]] + [[v] for v in adds],
            "out": [None] + kth_stream(k, nums, adds), **({"visible": True} if vis else {})}


def tw_case(ops, args, vis=False):
    return {"ops": ops, "args": args, "out": twitter_brute(ops, args),
            **({"visible": True} if vis else {})}


def med_case(ops, args, vis=False):
    return {"ops": ops, "args": args, "out": median_sim(ops, args),
            **({"visible": True} if vis else {})}


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


R4 = lambda n: [rng.randint(-10 ** 4, 10 ** 4) for _ in range(n)]  # noqa: E731

# stress inputs, fixed by the seed
KTH_A = (1, R4(10000), R4(10000))
KTH_B = (5000, R4(10000), R4(10000))
KTH_C = (10000, R4(9999), R4(10000))
STONES_30 = [rng.randint(1, 1000) for _ in range(30)]
PTS_BIG = [[rng.randint(-10 ** 4, 10 ** 4), rng.randint(-10 ** 4, 10 ** 4)] for _ in range(10000)]
PTS_RING = [[x, y] for x in range(-30, 31) for y in range(-30, 31) if x * x + y * y in (25, 50, 65)]
ARR_EQUAL = [7] * 100000
ARR_ASC = sorted(R4(100000))
ARR_RAND = R4(100000)
TASKS_BIG = [chr(65 + rng.randint(0, 25)) for _ in range(10000)]
TASKS_SKEW = ["A"] * 5000 + [chr(66 + rng.randint(0, 24)) for _ in range(5000)]
TW_BIG = twitter_case(30000, 500)
TW_DENSE = twitter_case(30000, 20, p_post=0.3, p_feed=0.4, p_follow=0.25)
MED_MIX = med_ops([rng.randint(-10 ** 5, 10 ** 5) for _ in range(25000)])
MED_BATCH = med_ops([rng.randint(-10 ** 5, 10 ** 5) for _ in range(25000)], find_every=0,
                    finds_after=25000)

MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "kth-largest-element-in-a-stream",
 "story": {
   "title": "The Tripwire",
   "brief": "<p>The order's first requirement is a tripwire. Threat assessments stream in "
            "from four hundred listening posts, one reading at a time, without end.</p>"
            "<p>Deterrence triggers on the <em>k</em>th most severe reading ever recorded — "
            "not the worst, which could be a glitch, but the kth, which cannot be. After every "
            "new reading the tripwire needs the current kth largest. Re-ranking the whole "
            "history each time will not keep up with the stream.</p>",
   "directive": "Maintain the kth largest value of a growing stream.",
   "reward": "The tripwire settles at the third-worst reading on record. Every reading above "
             "it came from one quadrant — the one the seed bank is pointed at."
 },
 "spec": {
   "statement": "<p>Design a class that finds the <code>k</code><sup>th</sup> largest element "
                "in a stream — the kth largest in sorted order, not the kth distinct.</p>"
                "<ul>"
                "<li><code>KthLargest(int k, int[] nums)</code> initialises the object with "
                "<code>k</code> and the stream so far.</li>"
                "<li><code>int add(int val)</code> appends <code>val</code> to the stream and "
                "returns the kth largest element.</li>"
                "</ul>",
   "examples": [
     {"input": '["KthLargest","add","add","add","add","add"]\n'
               '[[3,[4,5,8,2]],[3],[5],[10],[9],[4]]',
      "output": "[null,4,5,5,8,8]", "explain": None},
     {"input": '["KthLargest","add","add","add","add"]\n[[4,[7,7,7,7,8,3]],[2],[10],[9],[9]]',
      "output": "[null,7,7,7,8]", "explain": "Duplicates count: 7 appears several times."},
   ],
   "constraints": ["0 <= nums.length <= 10^4", "1 <= k <= nums.length + 1",
                   "-10^4 <= nums[i], val <= 10^4", "at most 10^4 calls to add",
                   "there are at least k elements whenever add returns"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass KthLargest {\n\n    public KthLargest(int k, int[] nums) {\n        \n    }\n\n    public int add(int val) {\n        \n    }\n}",
   "python": "class KthLargest:\n\n    def __init__(self, k: int, nums: List[int]):\n        pass\n\n    def add(self, val: int) -> int:\n        pass",
 },
 "judge": {"kind": "design", "design_class": "KthLargest", "compare": "exact",
           "timeout": {"java": 10, "python": 10}, "time_limit_ms": {"java": 30, "python": 80}},
 "tests": [
   kth_case(3, [4, 5, 8, 2], [3, 5, 10, 9, 4], True),
   kth_case(4, [7, 7, 7, 7, 8, 3], [2, 10, 9, 9], True),
   kth_case(1, [], [-3, -2, -4, 0, 4]),
   kth_case(2, [0], [-1, 1, -2, -4, 3]),
   kth_case(3, [5, -1], [2, 1, -1, 3, 4]),
   kth_case(1, [-10000, 10000], [10000, -10000, 0]),
   kth_case(*KTH_A), kth_case(*KTH_B), kth_case(*KTH_C),
 ],
 "hints": [
   "You never need the elements below the kth largest again — once something has k larger "
   "values above it, it can never become the answer.",
   "Keep only the k largest values seen so far. Of those, which one is the answer? What "
   "structure gives you that one in O(1) and lets you drop it in O(log k)?",
   "A MIN-heap of size k: push each value, and if the heap grows past k, pop the smallest. "
   "The root is the kth largest. Trim in the constructor too — nums can be longer than k. "
   "Re-sorting on every add is O(n log n) per call; the heap is O(log k).",
 ],
 "complexity": {"time": "O(log k) per add", "space": "O(k)"},
 "viz": "heap", "viz_input": {"k": 3, "nums": [4, 5, 8, 2], "adds": [3, 5, 10, 9, 4]},
 "reference": {
   "java": """import java.util.*;

class KthLargest {
    private final PriorityQueue<Integer> heap = new PriorityQueue<>();
    private final int k;

    public KthLargest(int k, int[] nums) {
        this.k = k;
        for (int v : nums) add(v);
    }

    public int add(int val) {
        heap.offer(val);
        if (heap.size() > k) heap.poll();
        return heap.peek();
    }
}""",
   "python": """import heapq


class KthLargest:

    def __init__(self, k, nums):
        self.k = k
        self.heap = list(nums)
        heapq.heapify(self.heap)
        while len(self.heap) > k:
            heapq.heappop(self.heap)

    def add(self, val):
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)
        return self.heap[0]""",
 },
 "wrong": {
   "note": "Loads every initial value without trimming the heap to k, so the root is too "
           "small whenever nums started longer than k.",
   "java": """import java.util.*;

class KthLargest {
    private final PriorityQueue<Integer> heap = new PriorityQueue<>();
    private final int k;

    public KthLargest(int k, int[] nums) {
        this.k = k;
        for (int v : nums) heap.offer(v);
    }

    public int add(int val) {
        heap.offer(val);
        if (heap.size() > k) heap.poll();
        return heap.peek();
    }
}""",
 },
 "slow": {
   "note": "Correct, but re-sorts the whole history on every add.",
   "java": """import java.util.*;

class KthLargest {
    private final List<Integer> all = new ArrayList<>();
    private final int k;

    public KthLargest(int k, int[] nums) {
        this.k = k;
        for (int v : nums) all.add(v);
    }

    public int add(int val) {
        all.add(val);
        Collections.sort(all);
        return all.get(all.size() - k);
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "last-stone-weight",
 "limits": {"stones.length": [1, 30], "stones[i]": [1, 1000]},
 "story": {
   "title": "Attrition",
   "brief": "<p>Before the Council signs anything it wants the war game. In the model the "
            "two strongest fleets always engage first: the lighter one is destroyed and the "
            "heavier limps on with the difference. Equal fleets annihilate each other.</p>"
            "<p>Play it out until at most one fleet remains.</p>",
   "directive": "Smash the two heaviest stones until at most one is left; return its weight or 0.",
   "reward": "Every run ends the same way: one small fleet, a fraction of anything that "
             "started. The Council reads the summary and calls it victory. You read the logs."
 },
 "spec": {
   "statement": "<p>You are given an array <code>stones</code> where "
                "<code>stones[i]</code> is the weight of the i<sup>th</sup> stone.</p>"
                "<p>Each turn, take the two <strong>heaviest</strong> stones, with weights "
                "<code>x &lt;= y</code>, and smash them together:</p>"
                "<ul><li>if <code>x == y</code>, both are destroyed;</li>"
                "<li>otherwise <code>x</code> is destroyed and <code>y</code> becomes "
                "<code>y - x</code>.</li></ul>"
                "<p>When at most one stone is left, return its weight, or <code>0</code> if "
                "none remain.</p>",
   "examples": [
     {"input": "stones = [2,7,4,1,8,1]", "output": "1",
      "explain": "8,7 → 1; then 4,2 → 2; then 2,1 → 1; then 1,1 → 0; one stone of weight 1 remains."},
     {"input": "stones = [1]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= stones.length <= 30", "1 <= stones[i] <= 1000"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int lastStoneWeight(int[] stones) {\n        \n    }\n}",
   "python": "class Solution:\n    def lastStoneWeight(self, stones: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "lastStoneWeight", "args": ["stones"],
           "arg_types": {"stones": "int[]"}, "compare": "exact",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"stones": v}, last_stone(v), vis) for v, vis in [
     ([2, 7, 4, 1, 8, 1], True), ([1], True), ([2, 2], False), ([3, 7, 2], False),
     ([10, 4, 2, 10], False), ([1, 3], False), ([1000] * 30, False),
     ([1, 1, 1, 1, 1, 1, 1], False), (STONES_30, False)]],
 "hints": [
   "Every turn needs the two largest values of a collection that keeps changing — "
   "re-sorting each time works, but something does this job natively.",
   "A max-heap: pop twice to get y and x; if they differ, push y - x back.",
   "Java's PriorityQueue is a MIN-heap by default — pass Collections.reverseOrder(). Python's "
   "heapq is also a min-heap, so push negated weights. Smashing the two LIGHTEST stones "
   "is the classic mistake. O(n log n).",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(n)"},
 "viz": "heap", "viz_input": {"stones": [2, 7, 4, 1, 8, 1]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int lastStoneWeight(int[] stones) {
        PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
        for (int s : stones) heap.offer(s);
        while (heap.size() > 1) {
            int y = heap.poll(), x = heap.poll();
            if (y != x) heap.offer(y - x);
        }
        return heap.isEmpty() ? 0 : heap.peek();
    }
}""",
   "python": """import heapq


class Solution:
    def lastStoneWeight(self, stones):
        heap = [-s for s in stones]
        heapq.heapify(heap)
        while len(heap) > 1:
            y, x = -heapq.heappop(heap), -heapq.heappop(heap)
            if y != x:
                heapq.heappush(heap, -(y - x))
        return -heap[0] if heap else 0""",
 },
 "wrong": {
   "note": "Uses Java's default min-heap, so it smashes the two lightest stones.",
   "java": """import java.util.*;

class Solution {
    public int lastStoneWeight(int[] stones) {
        PriorityQueue<Integer> heap = new PriorityQueue<>();
        for (int s : stones) heap.offer(s);
        while (heap.size() > 1) {
            int x = heap.poll(), y = heap.poll();
            if (y != x) heap.offer(y - x);
        }
        return heap.isEmpty() ? 0 : heap.peek();
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "k-closest-points-to-origin",
 "limits": {"points.length": [1, 10000], "points[i]": [-10000, 10000], "k": [1, 10000]},
 "story": {
   "title": "Nearest Neighbours",
   "brief": "<p>In a dark forest the nearest neighbours are the most dangerous: they hear a "
            "broadcast first, and they could reach you first.</p>"
            "<p>The order wants the <em>k</em> systems closest to Sol on the survey plane, by "
            "straight-line distance. You do not need them ranked among themselves — only "
            "exactly the k nearest.</p>",
   "directive": "Return the k points closest to the origin, in any order.",
   "reward": "The nearest system on the list is three suns circling a common centre. It is "
             "where the seed bank is going."
 },
 "spec": {
   "statement": "<p>Given an array <code>points</code> where "
                "<code>points[i] = [x<sub>i</sub>, y<sub>i</sub>]</code> is a point on the "
                "X-Y plane, and an integer <code>k</code>, return the <code>k</code> points "
                "closest to the origin <code>(0, 0)</code> by Euclidean distance.</p>"
                "<p>The answer may be in any order. It is guaranteed to be unique except for "
                "the order — when several points tie at the cut-off distance, any of them is "
                "accepted here.</p>",
   "examples": [
     {"input": "points = [[1,3],[-2,2]], k = 1", "output": "[[-2,2]]",
      "explain": "(1,3) is at distance √10, (-2,2) at √8."},
     {"input": "points = [[3,3],[5,-1],[-2,4]], k = 2", "output": "[[3,3],[-2,4]]",
      "explain": "[[-2,4],[3,3]] is also accepted."},
   ],
   "constraints": ["1 <= k <= points.length <= 10^4", "-10^4 <= x_i, y_i <= 10^4"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int[][] kClosest(int[][] points, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "kClosest", "args": ["points", "k"],
           "arg_types": {"points": "int[][]", "k": "int"}, "compare": "custom:k_closest_points",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"points": p, "k": k}, k_closest(p, k), vis) for p, k, vis in [
     ([[1, 3], [-2, 2]], 1, True), ([[3, 3], [5, -1], [-2, 4]], 2, True),
     # Manhattan and Euclidean disagree: |3|+|0| < |2|+|2| but 9 > 8
     ([[3, 0], [2, 2]], 1, False),
     ([[0, 1], [1, 0]], 2, False), ([[1, 1], [1, 1], [2, 2]], 2, False),
     ([[-5, 4], [-6, -5], [4, 6]], 2, False), ([[0, 0]], 1, False),
     ([[10000, 10000], [-10000, -10000], [0, 10000]], 1, False),
     (PTS_RING, 20, False), (PTS_BIG, 5000, False), (PTS_BIG, 10000, False), (PTS_BIG, 1, False)]],
 "hints": [
   "Only the ORDER of distances matters, so compare x² + y² and skip the square root.",
   "Sorting all points by distance and taking the first k is O(n log n) and accepted. Can "
   "you do better when k is much smaller than n?",
   "Keep a MAX-heap of size k keyed by distance: push each point, and pop the farthest when "
   "the heap exceeds k — O(n log k). Quickselect gets average O(n). Distance must be "
   "Euclidean: |x| + |y| ranks (3,0) ahead of (2,2), which is wrong.",
 ],
 "complexity": {"time": "O(n log k)", "space": "O(k)"},
 "viz": "heap", "viz_input": {"mode": "kclosest", "points": [[3, 3], [5, -1], [-2, 4], [1, 1], [0, 2], [-3, -3]], "k": 3},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[][] kClosest(int[][] points, int k) {
        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(dist(b), dist(a)));
        for (int[] p : points) {
            heap.offer(p);
            if (heap.size() > k) heap.poll();
        }
        return heap.toArray(new int[0][]);
    }

    private int dist(int[] p) {
        return p[0] * p[0] + p[1] * p[1];
    }
}""",
   "python": """import heapq


class Solution:
    def kClosest(self, points, k):
        heap = []
        for x, y in points:
            heapq.heappush(heap, (-(x * x + y * y), x, y))
            if len(heap) > k:
                heapq.heappop(heap)
        return [[x, y] for _, x, y in heap]""",
 },
 "wrong": {
   "note": "Ranks by Manhattan distance |x| + |y| instead of Euclidean.",
   "java": """import java.util.*;

class Solution {
    public int[][] kClosest(int[][] points, int k) {
        int[][] copy = points.clone();
        Arrays.sort(copy, Comparator.comparingInt(p -> Math.abs(p[0]) + Math.abs(p[1])));
        return Arrays.copyOf(copy, k);
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "kth-largest-element-in-an-array",
 "limits": {"nums.length": [1, 100000], "nums[i]": [-10000, 10000], "k": [1, 100000]},
 "story": {
   "title": "Flattened Spectrum",
   "brief": "<p>A hundred thousand candidate frequencies, and the transmitter must use the "
            "<em>k</em>th strongest: loud enough to be heard, not so loud it can be traced "
            "home.</p>"
            "<p>Someone has been jamming the catalogue. Whole stretches have been flattened to "
            "identical readings, and others re-ordered so they arrive already sorted. Sorting "
            "copes. A careless quickselect will not survive a catalogue built to break it.</p>",
   "directive": "Return the kth largest element of the array (duplicates count).",
   "reward": "The jamming has a signature. It began in 1971 — the same week the terminal "
             "in the archive log went dark."
 },
 "spec": {
   "statement": "<p>Given an integer array <code>nums</code> and an integer <code>k</code>, "
                "return the <code>k</code><sup>th</sup> largest element in the array.</p>"
                "<p>It is the kth largest in sorted order, <strong>not</strong> the kth "
                "distinct element.</p>"
                "<p>Can you solve it without sorting?</p>",
   "examples": [
     {"input": "nums = [3,2,1,5,6,4], k = 2", "output": "5", "explain": None},
     {"input": "nums = [3,2,3,1,2,4,5,5,6], k = 4", "output": "4",
      "explain": "In descending order: 6, 5, 5, 4 — the duplicate 5 counts."},
   ],
   "constraints": ["1 <= k <= nums.length <= 10^5", "-10^4 <= nums[i] <= 10^4"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int findKthLargest(int[] nums, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def findKthLargest(self, nums: List[int], k: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findKthLargest", "args": ["nums", "k"],
           "arg_types": {"nums": "int[]", "k": "int"}, "compare": "exact",
           "timeout": {"java": 10, "python": 10}, "time_limit_ms": {"java": 100, "python": 1000}},
 "tests": [t({"nums": v, "k": k}, kth_largest(v, k), vis) for v, k, vis in [
     ([3, 2, 1, 5, 6, 4], 2, True), ([3, 2, 3, 1, 2, 4, 5, 5, 6], 4, True),
     ([1], 1, False), ([2, 1], 2, False), ([-1, -1], 2, False), ([5, 5, 5, 1], 3, False),
     (ARR_RAND, 30000, False), (ARR_EQUAL, 50000, False), (ARR_ASC, 50000, False),
     (ARR_ASC, 1, False), (ARR_RAND, 100000, False)]],
 "hints": [
   "You do not need the whole array in order — only to know which value has exactly k - 1 "
   "values at or above it.",
   "A min-heap holding the k largest values seen so far has the answer at its root: O(n log "
   "k). Or partition like quicksort, but recurse into one side only.",
   "Quickselect is O(n) on average but O(n^2) on adversarial input: a fixed pivot on sorted "
   "data, and ANY two-way partition on 10^5 identical values — which this suite contains. "
   "Use a random pivot with three-way partitioning (less / equal / greater), or the heap. "
   "Deduplicating first answers a different question.",
 ],
 "complexity": {"time": "O(n log k)", "space": "O(k)"},
 "viz": "heap", "viz_input": {"mode": "kth", "nums": [3, 2, 3, 1, 2, 4, 5, 5, 6], "k": 4},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int findKthLargest(int[] nums, int k) {
        PriorityQueue<Integer> heap = new PriorityQueue<>();
        for (int v : nums) {
            heap.offer(v);
            if (heap.size() > k) heap.poll();
        }
        return heap.peek();
    }
}""",
   "python": """import heapq


class Solution:
    def findKthLargest(self, nums, k):
        heap = nums[:k]
        heapq.heapify(heap)
        for v in nums[k:]:
            if v > heap[0]:
                heapq.heapreplace(heap, v)
        return heap[0]""",
 },
 "wrong": {
   "note": "Ranks distinct values only, so duplicates are counted once.",
   "java": """import java.util.*;

class Solution {
    public int findKthLargest(int[] nums, int k) {
        TreeSet<Integer> distinct = new TreeSet<>(Collections.reverseOrder());
        for (int v : nums) distinct.add(v);
        Iterator<Integer> it = distinct.iterator();
        int ans = 0;
        for (int i = 0; i < k && it.hasNext(); i++) ans = it.next();
        return ans;
    }
}""",
 },
 "slow": {
   "note": "Correct, but a fixed-pivot two-way quickselect: O(n^2) on sorted or all-equal input.",
   "java": """class Solution {
    public int findKthLargest(int[] nums, int k) {
        int target = nums.length - k, lo = 0, hi = nums.length - 1;
        while (true) {
            int pivot = nums[hi], p = lo;
            for (int i = lo; i < hi; i++) {
                if (nums[i] <= pivot) {
                    int t = nums[i]; nums[i] = nums[p]; nums[p] = t;
                    p++;
                }
            }
            int t = nums[p]; nums[p] = nums[hi]; nums[hi] = t;
            if (p == target) return nums[p];
            if (p < target) lo = p + 1; else hi = p - 1;
        }
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "task-scheduler",
 "limits": {"tasks.length": [1, 10000], "n": [0, 100]},
 "story": {
   "title": "Transmitter Cooldown",
   "brief": "<p>There is one transmitter. It sends one message per cycle, each addressed to "
            "a target class <code>A</code>–<code>Z</code>, and after addressing a class it "
            "must wait at least <em>n</em> cycles before addressing that class again — "
            "otherwise the bursts interfere and the receiver hears only noise.</p>"
            "<p>Idle cycles are allowed. What is the fewest cycles that gets every message "
            "out?</p>",
   "directive": "Return the minimum number of intervals to run all tasks with cooldown n.",
   "reward": "Ten thousand messages, and the transmitter idles for nearly half the "
             "schedule. The bottleneck is the class that must hear most often — the class "
             "the order labels SOL."
 },
 "spec": {
   "statement": "<p>You are given an array of CPU <code>tasks</code>, each labelled with a "
                "letter <code>A</code> to <code>Z</code>, and a cooldown <code>n</code>. "
                "Each interval the CPU either completes one task or stays idle. Two tasks "
                "with the same label must be separated by at least <code>n</code> "
                "intervals.</p>"
                "<p>Tasks may run in any order. Return the minimum number of intervals "
                "needed to complete all of them.</p>",
   "examples": [
     {"input": 'tasks = ["A","A","A","B","B","B"], n = 2', "output": "8",
      "explain": "A → B → idle → A → B → idle → A → B."},
     {"input": 'tasks = ["A","C","A","B","D","B"], n = 1', "output": "6",
      "explain": "A → B → C → D → A → B: no idling needed."},
     {"input": 'tasks = ["A","A","A","B","B","B"], n = 3', "output": "10", "explain": None},
   ],
   "constraints": ["1 <= tasks.length <= 10^4", "tasks[i] is an uppercase English letter",
                   "0 <= n <= 100"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int leastInterval(char[] tasks, int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def leastInterval(self, tasks: List[str], n: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "leastInterval", "args": ["tasks", "n"],
           "arg_types": {"tasks": "char[]", "n": "int"}, "compare": "exact",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"tasks": list(s) if isinstance(s, str) else s, "n": n},
             least_interval(list(s), n), vis) for s, n, vis in [
     ("AAABBB", 2, True), ("ACABDB", 1, True), ("AAABBB", 3, True),
     ("AAABBB", 0, False), ("A", 100, False),
     # many distinct tasks fill every gap: the answer is just the task count
     ("AAABBBCCCDDD", 1, False), ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 25, False),
     ("AAAAAABCDEFG", 2, False), ("AABBCCDDE", 3, False),
     (TASKS_BIG, 37, False), (TASKS_BIG, 0, False), (TASKS_SKEW, 100, False),
     (["A"] * 10000, 100, False)]],
 "hints": [
   "The most frequent task is the bottleneck: if A appears m times, there are m - 1 gaps "
   "between them, and each gap must last at least n intervals.",
   "That gives a frame of (m - 1) * (n + 1) intervals plus a final row holding every task "
   "that ties for the maximum count. Other tasks slot into the gaps.",
   "If there are more tasks than idle slots, nothing ever idles and the answer is simply "
   "tasks.length — so return max(tasks.length, (m - 1) * (n + 1) + tiedCount). Forgetting "
   "that max is the usual bug. A max-heap plus cooldown queue simulation also works.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "heap", "viz_input": {"mode": "tasks", "tasks": ["A", "A", "A", "B", "B", "B", "C"], "n": 2},
 "reference": {
   "java": """class Solution {
    public int leastInterval(char[] tasks, int n) {
        int[] count = new int[26];
        int max = 0;
        for (char t : tasks) max = Math.max(max, ++count[t - 'A']);
        int tied = 0;
        for (int c : count) if (c == max) tied++;
        return Math.max(tasks.length, (max - 1) * (n + 1) + tied);
    }
}""",
   "python": """from collections import Counter


class Solution:
    def leastInterval(self, tasks, n):
        counts = Counter(tasks).values()
        top = max(counts)
        tied = sum(1 for c in counts if c == top)
        return max(len(tasks), (top - 1) * (n + 1) + tied)""",
 },
 "wrong": {
   "note": "Uses the idle-frame formula without max(tasks.length, ...), undercounting when "
           "the gaps overflow.",
   "java": """class Solution {
    public int leastInterval(char[] tasks, int n) {
        int[] count = new int[26];
        int max = 0;
        for (char t : tasks) max = Math.max(max, ++count[t - 'A']);
        int tied = 0;
        for (int c : count) if (c == max) tied++;
        return (max - 1) * (n + 1) + tied;
    }
}""",
 },
},

# ------------------------------------------------------------------ 6
{
 "id": "design-twitter",
 "story": {
   "title": "The Back Channel",
   "brief": "<p>The key that signed the order has been posting. Inside the Council's network "
            "there is a back channel: accounts that follow one another and post short "
            "numbered bulletins.</p>"
            "<p>To see what each account sees, build the channel yourself — posts, follows, "
            "unfollows, and each account's feed of the ten most recent bulletins from itself "
            "and everyone it follows, newest first.</p>",
   "directive": "Implement postTweet, getNewsFeed, follow and unfollow.",
   "reward": "Account 1 follows everyone and nobody follows it. Its feed is the whole back "
             "channel, newest first — and its own bulletins, four hundred of them, are "
             "coordinates."
 },
 "spec": {
   "statement": "<p>Design a simplified Twitter where users post tweets, follow and unfollow "
                "other users, and see the 10 most recent tweets in their news feed.</p>"
                "<ul>"
                "<li><code>Twitter()</code> initialises the object.</li>"
                "<li><code>void postTweet(int userId, int tweetId)</code> posts a new tweet. "
                "Each call uses a unique <code>tweetId</code>.</li>"
                "<li><code>List&lt;Integer&gt; getNewsFeed(int userId)</code> returns up to "
                "10 of the most recent tweet IDs posted by the user or by anyone they follow, "
                "ordered from most recent to least recent.</li>"
                "<li><code>void follow(int followerId, int followeeId)</code> — the follower "
                "starts following the followee.</li>"
                "<li><code>void unfollow(int followerId, int followeeId)</code> — the follower "
                "stops following the followee.</li>"
                "</ul>",
   "examples": [
     {"input": '["Twitter","postTweet","getNewsFeed","follow","postTweet","getNewsFeed","unfollow","getNewsFeed"]\n'
               '[[],[1,5],[1],[1,2],[2,6],[1],[1,2],[1]]',
      "output": "[null,null,[5],null,null,[6,5],null,[5]]",
      "explain": "After following 2, user 1 sees 2's newer tweet 6 first."},
   ],
   "constraints": ["1 <= userId, followerId, followeeId <= 500", "0 <= tweetId <= 10^4",
                   "all tweets have unique IDs", "a user cannot follow themselves",
                   "at most 3 * 10^4 calls in total"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Twitter {\n\n    public Twitter() {\n        \n    }\n\n    public void postTweet(int userId, int tweetId) {\n        \n    }\n\n    public List<Integer> getNewsFeed(int userId) {\n        \n    }\n\n    public void follow(int followerId, int followeeId) {\n        \n    }\n\n    public void unfollow(int followerId, int followeeId) {\n        \n    }\n}",
   "python": "class Twitter:\n\n    def __init__(self):\n        pass\n\n    def postTweet(self, userId: int, tweetId: int) -> None:\n        pass\n\n    def getNewsFeed(self, userId: int) -> List[int]:\n        pass\n\n    def follow(self, followerId: int, followeeId: int) -> None:\n        pass\n\n    def unfollow(self, followerId: int, followeeId: int) -> None:\n        pass",
 },
 "judge": {"kind": "design", "design_class": "Twitter",
           "void_ops": ["postTweet", "follow", "unfollow"], "compare": "exact",
           "timeout": {"java": 10, "python": 10}},
 "tests": [
   tw_case(["Twitter", "postTweet", "getNewsFeed", "follow", "postTweet", "getNewsFeed",
            "unfollow", "getNewsFeed"],
           [[], [1, 5], [1], [1, 2], [2, 6], [1], [1, 2], [1]], True),
   # unfollow by someone who has never followed anyone
   tw_case(["Twitter", "postTweet", "unfollow", "getNewsFeed"], [[], [1, 7], [1, 2], [1]]),
   # an empty feed, and following someone who never posts
   tw_case(["Twitter", "getNewsFeed", "follow", "getNewsFeed"], [[], [3], [3, 4], [3]]),
   # following twice, then unfollowing once, must fully unfollow
   tw_case(["Twitter", "postTweet", "follow", "follow", "unfollow", "getNewsFeed"],
           [[], [2, 11], [1, 2], [1, 2], [1, 2], [1]]),
   # more than 10 tweets, interleaved across three users
   tw_case(["Twitter", "follow", "follow"] + ["postTweet"] * 14 + ["getNewsFeed", "getNewsFeed"],
           [[], [1, 2], [1, 3]] + [[1 + i % 3, 100 + i] for i in range(14)] + [[1], [2]]),
   # a followee's tweets posted before the follow still appear
   tw_case(["Twitter", "postTweet", "postTweet", "follow", "getNewsFeed"],
           [[], [2, 1], [2, 2], [1, 2], [1]]),
   tw_case(*twitter_case(200, 5)),
   tw_case(*TW_BIG), tw_case(*TW_DENSE),
 ],
 "hints": [
   "Store each user's own tweets in posting order with a global timestamp, and each user's "
   "followees in a set. A feed is then the 10 newest across a handful of sorted lists.",
   "That is a 'merge k sorted lists, stop after 10' problem: push the newest tweet of each "
   "relevant user (including the user themselves) into a max-heap by timestamp, pop, and "
   "push that user's next-older tweet.",
   "Edge cases the suite checks: unfollow by someone with no follow set yet (no "
   "NullPointerException), following twice then unfollowing once, and users with no tweets. "
   "Use a Set for follows. Each feed is O(f + 10 log f) for f followees.",
 ],
 "complexity": {"time": "O(f log f) per feed", "space": "O(users + tweets)"},
 "viz": "heap", "viz_input": {"mode": "twitter", "ops": ["Twitter", "postTweet", "postTweet", "getNewsFeed", "follow", "postTweet", "postTweet", "getNewsFeed", "unfollow", "getNewsFeed"], "args": [[], [1, 5], [1, 3], [1], [1, 2], [2, 6], [1, 9], [1], [1, 2], [1]]},
 "reference": {
   "java": """import java.util.*;

class Twitter {
    private int clock = 0;
    private final Map<Integer, List<int[]>> tweets = new HashMap<>();   // {time, tweetId}
    private final Map<Integer, Set<Integer>> follows = new HashMap<>();

    public Twitter() {}

    public void postTweet(int userId, int tweetId) {
        tweets.computeIfAbsent(userId, u -> new ArrayList<>()).add(new int[]{clock++, tweetId});
    }

    public List<Integer> getNewsFeed(int userId) {
        // {time, tweetId, userId, index}: newest first
        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(b[0], a[0]));
        Set<Integer> users = new HashSet<>(follows.getOrDefault(userId, Set.of()));
        users.add(userId);
        for (int u : users) {
            List<int[]> list = tweets.get(u);
            if (list != null && !list.isEmpty()) {
                int i = list.size() - 1;
                heap.offer(new int[]{list.get(i)[0], list.get(i)[1], u, i});
            }
        }
        List<Integer> feed = new ArrayList<>();
        while (!heap.isEmpty() && feed.size() < 10) {
            int[] top = heap.poll();
            feed.add(top[1]);
            if (top[3] > 0) {
                int[] older = tweets.get(top[2]).get(top[3] - 1);
                heap.offer(new int[]{older[0], older[1], top[2], top[3] - 1});
            }
        }
        return feed;
    }

    public void follow(int followerId, int followeeId) {
        follows.computeIfAbsent(followerId, u -> new HashSet<>()).add(followeeId);
    }

    public void unfollow(int followerId, int followeeId) {
        Set<Integer> s = follows.get(followerId);
        if (s != null) s.remove(followeeId);
    }
}""",
   "python": """import heapq


class Twitter:

    def __init__(self):
        self.clock = 0
        self.tweets = {}      # user -> [(time, tweetId)]
        self.follows = {}     # user -> set of followees

    def postTweet(self, userId, tweetId):
        self.tweets.setdefault(userId, []).append((self.clock, tweetId))
        self.clock += 1

    def getNewsFeed(self, userId):
        heap = []
        for u in self.follows.get(userId, set()) | {userId}:
            t = self.tweets.get(u)
            if t:
                heap.append((-t[-1][0], t[-1][1], u, len(t) - 1))
        heapq.heapify(heap)
        feed = []
        while heap and len(feed) < 10:
            _, tid, u, i = heapq.heappop(heap)
            feed.append(tid)
            if i:
                time, older = self.tweets[u][i - 1]
                heapq.heappush(heap, (-time, older, u, i - 1))
        return feed

    def follow(self, followerId, followeeId):
        self.follows.setdefault(followerId, set()).add(followeeId)

    def unfollow(self, followerId, followeeId):
        self.follows.get(followerId, set()).discard(followeeId)""",
 },
 "wrong": {
   "note": "unfollow assumes the follower already has a follow set, and throws a "
           "NullPointerException for someone who never followed anyone.",
   "java": """import java.util.*;

class Twitter {
    private int clock = 0;
    private final Map<Integer, List<int[]>> tweets = new HashMap<>();
    private final Map<Integer, Set<Integer>> follows = new HashMap<>();

    public Twitter() {}

    public void postTweet(int userId, int tweetId) {
        tweets.computeIfAbsent(userId, u -> new ArrayList<>()).add(new int[]{clock++, tweetId});
    }

    public List<Integer> getNewsFeed(int userId) {
        List<int[]> all = new ArrayList<>(tweets.getOrDefault(userId, List.of()));
        for (int u : follows.getOrDefault(userId, Set.of())) all.addAll(tweets.getOrDefault(u, List.of()));
        all.sort((a, b) -> Integer.compare(b[0], a[0]));
        List<Integer> feed = new ArrayList<>();
        for (int i = 0; i < Math.min(10, all.size()); i++) feed.add(all.get(i)[1]);
        return feed;
    }

    public void follow(int followerId, int followeeId) {
        follows.computeIfAbsent(followerId, u -> new HashSet<>()).add(followeeId);
    }

    public void unfollow(int followerId, int followeeId) {
        follows.get(followerId).remove(followeeId);
    }
}""",
 },
},

# ------------------------------------------------------------------ 7 (BOSS)
{
 "id": "find-median-from-data-stream",
 "story": {
   "title": "The Deterrence Index",
   "brief": "<p>Deterrence is not a weapon. It is a number: the probability, as the enemy "
            "estimates it, that the Swordholder will really broadcast.</p>"
            "<p>The order wants that number tracked live, as the <em>median</em> of every "
            "readiness reading ever taken — not the mean, which one panicked reading can "
            "drag, but the median. Readings arrive without pause, and the median must be "
            "ready the instant after any of them. Keep the history as one list and sort it "
            "on demand, and you will be sorting for the rest of your career.</p>",
   "directive": "Support addNum and findMedian over a stream of integers.",
   "reward": "The median holds above the line. Deterrence is credible, the schedule is "
             "complete — and the first slot, reserved for the first system to be told, "
             "carries a name nobody on the Council recognises."
 },
 "spec": {
   "statement": "<p>The <strong>median</strong> is the middle value of an ordered list; for "
                "an even number of values it is the mean of the two middle values.</p>"
                "<ul>"
                "<li><code>MedianFinder()</code> initialises the object.</li>"
                "<li><code>void addNum(int num)</code> adds <code>num</code> from the data "
                "stream.</li>"
                "<li><code>double findMedian()</code> returns the median of all elements so "
                "far. Answers within 10<sup>-5</sup> of the true value are accepted.</li>"
                "</ul>",
   "examples": [
     {"input": '["MedianFinder","addNum","addNum","findMedian","addNum","findMedian"]\n'
               '[[],[1],[2],[],[3],[]]',
      "output": "[null,null,null,1.5,null,2.0]", "explain": None},
   ],
   "constraints": ["-10^5 <= num <= 10^5",
                   "there is at least one element before findMedian is called",
                   "at most 5 * 10^4 calls to addNum and findMedian"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass MedianFinder {\n\n    public MedianFinder() {\n        \n    }\n\n    public void addNum(int num) {\n        \n    }\n\n    public double findMedian() {\n        \n    }\n}",
   "python": "class MedianFinder:\n\n    def __init__(self):\n        pass\n\n    def addNum(self, num: int) -> None:\n        pass\n\n    def findMedian(self) -> float:\n        pass",
 },
 "judge": {"kind": "design", "design_class": "MedianFinder", "void_ops": ["addNum"],
           "compare": "custom:median_stream", "timeout": {"java": 10, "python": 10},
           "time_limit_ms": {"java": 60, "python": 250}},
 "tests": [
   med_case(["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"],
            [[], [1], [2], [], [3], []], True),
   med_case(*med_ops([5])),
   med_case(*med_ops([-1, -2, -3, -4, -5])),
   med_case(*med_ops([6, 10, 2, 6, 5, 0, 6, 3, 1, 0, 0])),
   med_case(*med_ops([100000, -100000, 100000, -100000, 0])),
   med_case(*med_ops(list(range(20, 0, -1)), find_every=1)),
   med_case(*med_ops([7] * 9)),
   med_case(*MED_MIX), med_case(*MED_BATCH),
 ],
 "hints": [
   "The median only depends on the middle of the sorted order. What if you kept the lower "
   "half and the upper half separately, and could see the boundary of each instantly?",
   "Two heaps: a MAX-heap for the lower half and a MIN-heap for the upper half, kept within "
   "one element of each other in size. The median is the top of the larger one, or the "
   "mean of both tops.",
   "On each add: push into the max-heap, move its top to the min-heap, and if the min-heap "
   "is now bigger, move its top back. That keeps every lower value <= every upper value. "
   "Divide by 2.0, not 2 — integer division turns 1.5 into 1. O(log n) per add, O(1) per "
   "median; sorting on every findMedian is the slow version.",
 ],
 "complexity": {"time": "O(log n) add, O(1) median", "space": "O(n)"},
 "viz": "heap", "viz_input": {"mode": "median", "nums": [5, 15, 1, 3, 8, 7]},
 "reference": {
   "java": """import java.util.*;

class MedianFinder {
    private final PriorityQueue<Integer> low = new PriorityQueue<>(Collections.reverseOrder());
    private final PriorityQueue<Integer> high = new PriorityQueue<>();

    public MedianFinder() {}

    public void addNum(int num) {
        low.offer(num);
        high.offer(low.poll());
        if (high.size() > low.size()) low.offer(high.poll());
    }

    public double findMedian() {
        if (low.size() > high.size()) return low.peek();
        return (low.peek() + high.peek()) / 2.0;
    }
}""",
   "python": """import heapq


class MedianFinder:

    def __init__(self):
        self.low = []    # max-heap, stored negated
        self.high = []   # min-heap

    def addNum(self, num):
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self):
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2""",
 },
 "wrong": {
   "note": "Averages the two middle values with integer division, so 1.5 comes back as 1.",
   "java": """import java.util.*;

class MedianFinder {
    private final PriorityQueue<Integer> low = new PriorityQueue<>(Collections.reverseOrder());
    private final PriorityQueue<Integer> high = new PriorityQueue<>();

    public MedianFinder() {}

    public void addNum(int num) {
        low.offer(num);
        high.offer(low.poll());
        if (high.size() > low.size()) low.offer(high.poll());
    }

    public double findMedian() {
        if (low.size() > high.size()) return low.peek();
        return (low.peek() + high.peek()) / 2;
    }
}""",
 },
 "slow": {
   "note": "Correct, but sorts the entire history on every findMedian.",
   "java": """import java.util.*;

class MedianFinder {
    private final List<Integer> all = new ArrayList<>();

    public MedianFinder() {}

    public void addNum(int num) {
        all.add(num);
    }

    public double findMedian() {
        Collections.sort(all);
        int n = all.size();
        if (n % 2 == 1) return all.get(n / 2);
        return (all.get(n / 2 - 1) + all.get(n / 2)) / 2.0;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "DETERRENCE",
 "title": "End of Chapter Eight",
 "text": "The schedule is complete.\n\n"
         "Four hundred systems, ranked by who would hear first and who could reach us first. "
         "One transmitter, its cooldowns honoured. A tripwire set at the kth-worst reading on "
         "record, and a deterrence index whose median has not dipped below the line in the "
         "eleven days you have watched it.\n\n"
         "You trace the key that signed the order. It was not forged inside the Council's "
         "network. It was generated on the hull of the object in orbit — grown, like "
         "everything else about it — and it has been posting on the back channel since "
         "1971.\n\n"
         "The seed bank is asking for protection. If anything touches it, every system on the "
         "list learns where every other system is. That is the deterrence. That is what is "
         "being deterred.\n\n"
         "At the top of the list is its destination: the nearest system, three suns around a "
         "common centre.\n\n"
         "The director asks the only question that matters before anyone signs. Is there any "
         "orbit around three suns where water stays liquid long enough for something to "
         "grow?\n\n"
         "There is no formula for that. There is only the search."
}

if __name__ == "__main__":
    apply(8, MISSIONS, cinematic=CINEMATIC)
