#!/usr/bin/env python3
"""Chapter 12 — STRIKE ROUTES, all 6 missions (Advanced Graphs).

Every expected output comes from a solver cross-checked against an independent
brute force on random small inputs: Dijkstra against Floyd-Warshall, Hierholzer
against backtracking, Prim against Kruskal, a min-max Dijkstra against "raise the
water one step at a time", Kahn's algorithm against trying every letter order,
and Bellman-Ford against enumerating every route.

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import heapq
import itertools
import random
import string
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(12)
LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
INF = float("inf")


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def delay(times, n, k):
    adj = [[] for _ in range(n + 1)]
    for u, v, w in times:
        adj[u].append((v, w))
    dist = [INF] * (n + 1)
    dist[k] = 0
    pq = [(0, k)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(pq, (d + w, v))
    worst = max(dist[1:])
    return -1 if worst == INF else worst


def delay_brute(times, n, k):
    d = [[INF] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][i] = 0
    for u, v, w in times:
        d[u][v] = min(d[u][v], w)
    for m in range(1, n + 1):
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                if d[i][m] + d[m][j] < d[i][j]:
                    d[i][j] = d[i][m] + d[m][j]
    worst = max(d[k][1:])
    return -1 if worst == INF else worst


def itinerary(tickets):
    """Hierholzer: lexicographically smallest Eulerian trail from JFK."""
    adj = {}
    for a, b in sorted(tickets, reverse=True):
        adj.setdefault(a, []).append(b)
    route, stack = [], ["JFK"]
    while stack:
        while adj.get(stack[-1]):
            stack.append(adj[stack[-1]].pop())
        route.append(stack.pop())
    return route[::-1]


def itinerary_brute(tickets):
    adj = {}
    for a, b in sorted(tickets):
        adj.setdefault(a, []).append(b)
    total = len(tickets) + 1
    path = ["JFK"]

    def go(u):
        if len(path) == total:
            return True
        nbs = adj.get(u, [])
        for i in range(len(nbs)):
            v = nbs.pop(i)
            path.append(v)
            if go(v):
                return True
            path.pop()
            nbs.insert(i, v)
        return False

    assert go("JFK")
    return path


def mst(points):
    n = len(points)
    best = [INF] * n
    used = [False] * n
    best[0] = 0
    total = 0
    for _ in range(n):
        u = min((i for i in range(n) if not used[i]), key=lambda i: best[i])
        used[u] = True
        total += best[u]
        ux, uy = points[u]
        for v in range(n):
            if not used[v]:
                d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                if d < best[v]:
                    best[v] = d
    return total


def mst_brute(points):
    """Kruskal over every pair."""
    n = len(points)
    edges = sorted((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), i, j)
                   for i in range(n) for j in range(i + 1, n))
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    total = 0
    for w, i, j in edges:
        a, b = find(i), find(j)
        if a != b:
            parent[a] = b
            total += w
    return total


def swim(grid):
    n = len(grid)
    best = [[INF] * n for _ in range(n)]
    best[0][0] = grid[0][0]
    pq = [(grid[0][0], 0, 0)]
    while pq:
        t_, r, c = heapq.heappop(pq)
        if (r, c) == (n - 1, n - 1):
            return t_
        if t_ > best[r][c]:
            continue
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < n and 0 <= nc < n:
                nt = max(t_, grid[nr][nc])
                if nt < best[nr][nc]:
                    best[nr][nc] = nt
                    heapq.heappush(pq, (nt, nr, nc))
    raise AssertionError


def swim_brute(grid):
    """Raise the water one unit at a time and flood-fill until the corner is reached."""
    n = len(grid)
    for level in range(n * n):
        if grid[0][0] > level:
            continue
        seen = {(0, 0)}
        q = deque([(0, 0)])
        while q:
            r, c = q.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and grid[nr][nc] <= level:
                    seen.add((nr, nc))
                    q.append((nr, nc))
        if (n - 1, n - 1) in seen:
            return level
    raise AssertionError


def alien(words):
    """Smallest-letter-first Kahn order, or "" if the words contradict themselves."""
    letters = sorted({c for w in words for c in w})
    after = {c: [] for c in letters}
    indeg = {c: 0 for c in letters}
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if y not in after[x]:
                    after[x].append(y)
                    indeg[y] += 1
                break
        else:
            if len(a) > len(b):
                return ""
    heap = [c for c in letters if indeg[c] == 0]
    heapq.heapify(heap)
    out = []
    while heap:
        c = heapq.heappop(heap)
        out.append(c)
        for d in after[c]:
            indeg[d] -= 1
            if indeg[d] == 0:
                heapq.heappush(heap, d)
    return "".join(out) if len(out) == len(letters) else ""


def alien_consistent(words, order):
    rank = {c: i for i, c in enumerate(order)}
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


def alien_brute(words):
    letters = sorted({c for w in words for c in w})
    return any(alien_consistent(words, p) for p in itertools.permutations(letters))


def cheapest(n, flights, src, dst, k):
    price = [INF] * n
    price[src] = 0
    for _ in range(k + 1):
        nxt = price[:]
        for a, b, p in flights:
            if price[a] + p < nxt[b]:
                nxt[b] = price[a] + p
        price = nxt
    return -1 if price[dst] == INF else price[dst]


def cheapest_brute(n, flights, src, dst, k):
    out = [[] for _ in range(n)]
    for a, b, p in flights:
        out[a].append((b, p))
    best = INF

    def walk(u, cost, edges):
        nonlocal best
        if u == dst:
            best = min(best, cost)
        if edges == k + 1:
            return
        for v, p in out[u]:
            walk(v, cost + p, edges + 1)

    walk(src, 0, 0)
    return -1 if best == INF else best


# ============================================================= generators

def weighted_digraph(n, m, lo, hi, base=1):
    m = min(m, n * (n - 1))
    pairs = {}
    while len(pairs) < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            pairs.setdefault((a + base, b + base), rng.randint(lo, hi))
    out = [[a, b, w] for (a, b), w in pairs.items()]
    rng.shuffle(out)
    return out


def flight_graph(n, m, lo=1, hi=10000):
    """Directed flights, at most one per ordered pair, m <= n(n-1)/2 as LeetCode states."""
    return weighted_digraph(n, min(m, n * (n - 1) // 2), lo, hi, base=0)


def codes(k, alphabet=UPPER):
    seen = {}
    while len(seen) < k:
        c = "".join(rng.choice(alphabet) for _ in range(3))
        if c != "JFK":
            seen.setdefault(c, None)
    return list(seen)


def walk_tickets(length, pool):
    """A random route from JFK; its hops, shuffled, always admit an itinerary."""
    cur, out = "JFK", []
    for _ in range(length):
        nxt = rng.choice(pool + ["JFK"])
        while nxt == cur:
            nxt = rng.choice(pool + ["JFK"])
        out.append([cur, nxt])
        cur = nxt
    rng.shuffle(out)
    return out


def backtrack_trap(k):
    """Lexicographic order sends a backtracking search into AAA first, where k loops
    can be done in k! orders — every one of which strands the JFK -> BBB loop."""
    qs = [f"Q{chr(65 + i // 26)}{chr(65 + i % 26)}" for i in range(k)]
    tickets = [["JFK", "BBB"], ["BBB", "JFK"], ["JFK", "AAA"], ["AAA", "ZZZ"]]
    for q in qs:
        tickets += [["AAA", q], [q, "AAA"]]
    rng.shuffle(tickets)
    return tickets


def distinct_points(n, lo, hi):
    seen = {}
    while len(seen) < n:
        seen.setdefault((rng.randint(lo, hi), rng.randint(lo, hi)), None)
    return [list(p) for p in seen]


def perm_grid(n):
    vals = list(range(n * n))
    rng.shuffle(vals)
    return [vals[i * n:(i + 1) * n] for i in range(n)]


def spiral_grid(n):
    """Values climb along a clockwise spiral; the cheapest route hugs it."""
    g = [[0] * n for _ in range(n)]
    top, bot, left, right, v = 0, n - 1, 0, n - 1, 0
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            g[top][c] = v
            v += 1
        for r in range(top + 1, bot + 1):
            g[r][right] = v
            v += 1
        if top < bot:
            for c in range(right - 1, left - 1, -1):
                g[bot][c] = v
                v += 1
        if left < right:
            for r in range(bot - 1, top, -1):
                g[r][left] = v
                v += 1
        top, bot, left, right = top + 1, bot - 1, left + 1, right - 1
    return g


def snake_low(n):
    """A low-valued snake winding through the grid; everything else is high."""
    g = [[0] * n for _ in range(n)]
    path = []
    for r in range(0, n, 2):
        row = [(r, c) for c in (range(n) if (r // 2) % 2 == 0 else range(n - 1, -1, -1))]
        path += row
        if r + 1 < n:
            path.append((r + 1, n - 1 if (r // 2) % 2 == 0 else 0))
    on = set(path)
    low = list(range(len(path)))
    high = list(range(len(path), n * n))
    rng.shuffle(high)
    for v, (r, c) in zip(low, path):
        g[r][c] = v
    it = iter(high)
    for r in range(n):
        for c in range(n):
            if (r, c) not in on:
                g[r][c] = next(it)
    return g


def alien_words(n, alpha, maxlen):
    """Random words sorted in a hidden alien order: always consistent."""
    order = list(alpha)
    rng.shuffle(order)
    rank = {c: i for i, c in enumerate(order)}
    words = {}
    n = min(n, sum(len(alpha) ** L for L in range(1, maxlen + 1)))
    while len(words) < n:
        words.setdefault("".join(rng.choice(alpha) for _ in range(rng.randint(1, maxlen))), None)
    return sorted(words, key=lambda w: [rank[c] for c in w])


def alien_broken(words):
    """Swap two adjacent words that differ at their first mismatch: a contradiction
    appears only if some other pair already orders those letters the other way."""
    w = words[:]
    i = rng.randrange(len(w) - 1)
    w[i], w[i + 1] = w[i + 1], w[i]
    return w


# ============================================================ self-checks

def _selfcheck():
    for _ in range(1500):
        n = rng.randint(1, 7)
        times = weighted_digraph(n, rng.randint(1, n * (n - 1)) if n > 1 else 0, 0, 9)
        k = rng.randint(1, n)
        if times:
            assert delay(times, n, k) == delay_brute(times, n, k)

        pool = codes(rng.randint(1, 4), "ABC")
        tk = walk_tickets(rng.randint(1, 9), pool)
        assert itinerary(tk) == itinerary_brute(tk), tk

        pts = distinct_points(rng.randint(1, 12), -20, 20)
        assert mst(pts) == mst_brute(pts)

        g = perm_grid(rng.randint(1, 6))
        assert swim(g) == swim_brute(g)

        alpha = LOWER[:rng.randint(1, 5)]
        ws = alien_words(rng.randint(1, 7), alpha, 4)
        if rng.random() < 0.5 and len(ws) > 1:
            ws = alien_broken(ws)
        if rng.random() < 0.15 and len(ws) > 1:
            ws = ws + [ws[-1][:-1]] if len(ws[-1]) > 1 else ws
        got = alien(ws)
        assert (got != "") == alien_brute(ws), ws
        assert got == "" or (alien_consistent(ws, got) and sorted(got) == sorted({c for w in ws for c in w}))

        nn = rng.randint(2, 6)
        fl = flight_graph(nn, rng.randint(0, nn * (nn - 1) // 2), 1, 20)
        s, d = rng.sample(range(nn), 2)
        kk = rng.randint(0, nn - 1)
        assert cheapest(nn, fl, s, d, kk) == cheapest_brute(nn, fl, s, d, kk)
    print("self-checks ok")


_selfcheck()


# ================================================================ test data

ND_EX1 = ([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2)


def nd_trap(n):
    """Cheap paths arrive late: a heavy direct edge from k to every node, and a
    zero-cost chain that reaches each node only after many hops. Fixing a node's
    distance when it is first PUSHED locks in the heavy edge."""
    times = [[1, v, 100] for v in range(3, n + 1)] + [[1, 2, 1]] + [[v, v + 1, 1] for v in range(2, n)]
    rng.shuffle(times)
    return times, n, 1


def nd_tests(cases):
    return [t({"times": tm, "n": n, "k": k}, delay(tm, n, k), vis) for (tm, n, k), vis in cases]


IT_EX1 = [["MUC", "LHR"], ["JFK", "MUC"], ["SFO", "SJC"], ["LHR", "SFO"]]
IT_EX2 = [["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]]
IT_LC = [["EZE", "AXA"], ["TIA", "ANU"], ["ANU", "JFK"], ["JFK", "ANU"], ["ANU", "EZE"], ["TIA", "ANU"],
         ["AXA", "TIA"], ["TIA", "JFK"], ["ANU", "TIA"], ["JFK", "TIA"]]

MST_EX1 = [[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]]
MST_EX2 = [[3, 12], [-2, 5], [-4, 1]]

SW_EX2 = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20],
          [10, 9, 8, 7, 6]]

FL_EX1 = (4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1)
FL_EX2 = (3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1)
FL_EX3 = (3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0)


def fl_tests(cases):
    return [t({"n": n, "flights": f, "src": s, "dst": d, "k": k}, cheapest(n, f, s, d, k), vis)
            for (n, f, s, d, k), vis in cases]


def fl_chain_trap(n):
    """A cheap long chain 0 -> 1 -> ... -> n-1 listed in order, plus a pricey direct
    flight. With k too small for the chain, only the direct flight counts — unless
    relaxation reuses prices set earlier in the same round."""
    f = [[i, i + 1, 1] for i in range(n - 1)] + [[0, n - 1, 10000]]
    return n, f, 0, n - 1, n // 3


FL_DENSE = flight_graph(100, 4950, 1, 10000)


# ================================================================== missions

M_DELAY = {
 "id": "network-delay-time",
 "limits": {"n": [1, 100], "k": [1, 100], "times.length": [1, 6000], "times[i]": [0, 100]},
 "story": {
   "title": "Warning Relay",
   "brief": "<p>The photoid is real, and it is fast. Whatever it is aimed at, every colony "
            "has to hear about it before it arrives. The warning goes out from one relay "
            "station and spreads along the network's one-way links.</p>"
            "<p>There are <code>n</code> relays, numbered <code>1</code> to <code>n</code>. "
            "A link <code>[u, v, w]</code> carries a message from relay <code>u</code> to "
            "relay <code>v</code> in <code>w</code> hours. The warning starts at relay "
            "<code>k</code>. How long until <em>every</em> relay has it? If some relay can "
            "never be reached, the answer is <code>-1</code>.</p>",
   "directive": "Return the time for all nodes to receive the signal, or -1.",
   "reward": "Thirty-one hours to reach the last relay — the warning will outrun the photoid by "
             "years. The Council stops asking whether it can warn everyone, and starts asking "
             "what to tell them."
 },
 "spec": {
   "statement": "<p>You are given a network of <code>n</code> nodes, labeled from "
                "<code>1</code> to <code>n</code>. You are also given <code>times</code>, a "
                "list of travel times as directed edges <code>times[i] = (u<sub>i</sub>, "
                "v<sub>i</sub>, w<sub>i</sub>)</code>, where <code>u<sub>i</sub></code> is the "
                "source node, <code>v<sub>i</sub></code> is the target node, and "
                "<code>w<sub>i</sub></code> is the time it takes for a signal to travel from "
                "source to target.</p>"
                "<p>We will send a signal from a given node <code>k</code>. Return <em>the "
                "<strong>minimum</strong> time it takes for all the</em> <code>n</code> "
                "<em>nodes to receive the signal</em>. If it is impossible for all the "
                "<code>n</code> nodes to receive the signal, return <code>-1</code>.</p>",
   "examples": [
     {"input": "times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2", "output": "2", "explain": None},
     {"input": "times = [[1,2,1]], n = 2, k = 1", "output": "1", "explain": None},
     {"input": "times = [[1,2,1]], n = 2, k = 2", "output": "-1", "explain": None},
   ],
   "constraints": ["1 <= k <= n <= 100", "1 <= times.length <= 6000", "times[i].length == 3",
                   "1 <= u_i, v_i <= n", "u_i != v_i", "0 <= w_i <= 100",
                   "All the pairs (u_i, v_i) are unique (i.e., no multiple edges)."],
 },
 "starters": {
   "java": "class Solution {\n    public int networkDelayTime(int[][] times, int n, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "networkDelayTime", "args": ["times", "n", "k"],
           "arg_types": {"times": "int[][]", "n": "int", "k": "int"}, "compare": "exact"},
 "tests": nd_tests([
     (ND_EX1, True), (([[1, 2, 1]], 2, 1), True), (([[1, 2, 1]], 2, 2), True),
     (([[1, 2, 5], [1, 3, 1], [3, 2, 1]], 3, 1), False),
     (([[1, 2, 0], [2, 3, 0]], 3, 1), False),
     (([[1, 2, 1], [2, 1, 3]], 3, 2), False),
     (([[1, 2, 7], [1, 3, 9], [1, 6, 14], [2, 3, 10], [2, 4, 15], [3, 4, 11], [3, 6, 2],
        [4, 5, 6], [6, 5, 9]], 6, 1), False),
     (nd_trap(8), False),
     *[((weighted_digraph(n, m, lo, hi), n, rng.randint(1, n)), False)
       for n, m, lo, hi in ((5, 8, 0, 9), (10, 30, 1, 100), (20, 100, 0, 100), (12, 15, 1, 5),
                            (50, 1000, 0, 100), (100, 150, 1, 100))],
     ((weighted_digraph(100, 6000, 0, 100), 100, 1), False),
     ((weighted_digraph(100, 6000, 90, 100), 100, 37), False),
     (nd_trap(100), False),
 ]),
 "hints": [
   "\"Every relay has the message\" happens at the moment the <em>last</em> relay gets it. "
   "So find the earliest arrival time at every relay — the shortest path from k to each "
   "node — and take the maximum.",
   "Edges have different weights, so BFS order is not distance order. Dijkstra's algorithm: "
   "keep a min-heap of (time, node); the first time a node is popped, its time is final.",
   "dist[k] = 0, heap = [(0, k)]. Pop (d, u); skip it if d > dist[u] (a stale entry); for "
   "each edge u -> v with weight w, if d + w < dist[v], set dist[v] and push (dist[v], v). "
   "A node's distance is only final when it is <em>popped</em>, not when it is first "
   "pushed. Answer max(dist), or -1 if any is still infinite. O(E log V).",
 ],
 "complexity": {"time": "O(E log V)", "space": "O(V + E)"},
 "viz": "dijkstra", "viz_input": {"mode": "delay", "n": 5, "k": 1,
                                  "times": [[1, 2, 4], [1, 3, 1], [3, 2, 2], [2, 4, 1], [3, 4, 5],
                                            [4, 5, 3]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int networkDelayTime(int[][] times, int n, int k) {
        List<List<int[]>> adj = new ArrayList<>();
        for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
        for (int[] t : times) adj.get(t[0]).add(new int[]{t[1], t[2]});
        int[] dist = new int[n + 1];
        Arrays.fill(dist, Integer.MAX_VALUE);
        dist[k] = 0;
        PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
        pq.add(new int[]{0, k});
        while (!pq.isEmpty()) {
            int[] top = pq.poll();
            int d = top[0], u = top[1];
            if (d > dist[u]) continue;
            for (int[] e : adj.get(u)) {
                if (d + e[1] < dist[e[0]]) {
                    dist[e[0]] = d + e[1];
                    pq.add(new int[]{dist[e[0]], e[0]});
                }
            }
        }
        int worst = 0;
        for (int i = 1; i <= n; i++) {
            if (dist[i] == Integer.MAX_VALUE) return -1;
            worst = Math.max(worst, dist[i]);
        }
        return worst;
    }
}""",
   "python": """import heapq


class Solution:
    def networkDelayTime(self, times, n, k):
        adj = [[] for _ in range(n + 1)]
        for u, v, w in times:
            adj[u].append((v, w))
        dist = {}
        heap = [(0, k)]
        while heap:
            d, u = heapq.heappop(heap)
            if u in dist:
                continue
            dist[u] = d
            for v, w in adj[u]:
                if v not in dist:
                    heapq.heappush(heap, (d + w, v))
        return max(dist.values()) if len(dist) == n else -1""",
 },
 "wrong": {
   "note": "Marks a relay done the moment it is first PUSHED, so a cheaper route found "
           "later through another relay can never replace the first, dearer arrival time.",
   "java": """import java.util.*;

class Solution {
    public int networkDelayTime(int[][] times, int n, int k) {
        List<List<int[]>> adj = new ArrayList<>();
        for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
        for (int[] t : times) adj.get(t[0]).add(new int[]{t[1], t[2]});
        int[] dist = new int[n + 1];
        boolean[] seen = new boolean[n + 1];
        PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
        pq.add(new int[]{0, k});
        seen[k] = true;
        while (!pq.isEmpty()) {
            int[] top = pq.poll();
            for (int[] e : adj.get(top[1])) {
                if (seen[e[0]]) continue;
                seen[e[0]] = true;
                dist[e[0]] = top[0] + e[1];
                pq.add(new int[]{dist[e[0]], e[0]});
            }
        }
        int worst = 0;
        for (int i = 1; i <= n; i++) {
            if (!seen[i]) return -1;
            worst = Math.max(worst, dist[i]);
        }
        return worst;
    }
}""",
 },
}

M_ITINERARY = {
 "id": "reconstruct-itinerary",
 "limits": {"tickets.length": [1, 300]},
 "story": {
   "title": "The Scrambled Flight Log",
   "brief": "<p>The first evacuation shuttle has already flown its route, and the sophons "
            "have scrambled its log. What survives is every hop it made — each one a "
            "<code>[from, to]</code> pair of waypoint codes — in no particular order. (The "
            "fleet still names its waypoints after the old airports: the shuttle launched "
            "from <code>\"JFK\"</code>.)</p>"
            "<p>Rebuild the route: start at <code>\"JFK\"</code> and use every hop exactly "
            "once. Several routes may fit; dispatch always files the one that is "
            "alphabetically smallest when read as a list of codes, so return that one. At "
            "least one valid route is guaranteed.</p>",
   "directive": "Return the lexicographically smallest itinerary that uses every ticket once.",
   "reward": "The route reads back in order, and it matches the shuttle's fuel record hop for "
             "hop. Whatever scrambled the log had no access to the tanks."
 },
 "spec": {
   "statement": "<p>You are given a list of airline <code>tickets</code> where "
                "<code>tickets[i] = [from<sub>i</sub>, to<sub>i</sub>]</code> represent the "
                "departure and the arrival airports of one flight. Reconstruct the itinerary "
                "in order and return it.</p>"
                "<p>All of the tickets belong to a man who departs from <code>\"JFK\"</code>, "
                "thus, the itinerary must begin with <code>\"JFK\"</code>. If there are "
                "multiple valid itineraries, you should return the itinerary that has the "
                "smallest lexical order when read as a single string.</p>"
                "<ul><li>For example, the itinerary <code>[\"JFK\", \"LGA\"]</code> has a "
                "smaller lexical order than <code>[\"JFK\", \"LGB\"]</code>.</li></ul>"
                "<p>You may assume all tickets form at least one valid itinerary. You must "
                "use all the tickets once and only once.</p>",
   "examples": [
     {"input": 'tickets = [["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]]',
      "output": '["JFK","MUC","LHR","SFO","SJC"]', "explain": None},
     {"input": 'tickets = [["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]',
      "output": '["JFK","ATL","JFK","SFO","ATL","SFO"]',
      "explain": 'Another possible reconstruction is ["JFK","SFO","ATL","JFK","ATL","SFO"] but '
                 "it is larger in lexical order."},
   ],
   "constraints": ["1 <= tickets.length <= 300", "tickets[i].length == 2",
                   "from_i.length == 3", "to_i.length == 3",
                   "from_i and to_i consist of uppercase English letters.", "from_i != to_i"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<String> findItinerary(List<List<String>> tickets) {\n        \n    }\n}",
   "python": "class Solution:\n    def findItinerary(self, tickets: List[List[str]]) -> List[str]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findItinerary", "args": ["tickets"],
           "arg_types": {"tickets": "List<List<String>>"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 500, "python": 5000}},
 "tests": [t({"tickets": tk}, itinerary(tk), vis) for tk, vis in [
     (IT_EX1, True), (IT_EX2, True),
     ([["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]], False),
     ([["JFK", "AAA"], ["AAA", "JFK"], ["JFK", "BBB"]], False),
     ([["JFK", "ATL"], ["ATL", "JFK"], ["JFK", "ATL"], ["ATL", "JFK"]], False),
     (IT_LC, False),
     ([["JFK", "SFO"]], False),
     *[(walk_tickets(n, codes(k)), False)
       for n, k in ((6, 2), (12, 3), (25, 4), (60, 6), (120, 10), (200, 5), (300, 30), (300, 3))],
     (backtrack_trap(9), False),
     (backtrack_trap(14), False),
 ]],
 "hints": [
   "The tickets are edges of a directed graph, and an itinerary that uses every edge exactly "
   "once is an <em>Eulerian path</em>. Trying smallest destinations first with "
   "backtracking finds it, but a dead end discovered late can force the search through "
   "an exponential number of orders.",
   "Hierholzer's algorithm never backtracks. Walk greedily (smallest destination first, "
   "removing each ticket as you use it) until you are stuck. The airport you are stuck at "
   "belongs at the <em>end</em> of the itinerary. Back up one step and keep walking from "
   "there.",
   "Sort each airport's destinations (or keep them in a min-heap). dfs(a): while a has "
   "unused tickets, dfs(next smallest destination); then add a to the FRONT of the route "
   "(or append and reverse at the end). Call dfs(\"JFK\"). Every ticket is used once: "
   "O(E log E) for the sorting.",
 ],
 "complexity": {"time": "O(E log E)", "space": "O(E)"},
 "viz": "dijkstra", "viz_input": {"mode": "itinerary", "tickets": IT_EX2 + [["SFO", "JFK"], ["JFK", "MUC"]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    private final Map<String, PriorityQueue<String>> next = new HashMap<>();
    private final LinkedList<String> route = new LinkedList<>();

    public List<String> findItinerary(List<List<String>> tickets) {
        for (List<String> t : tickets)
            next.computeIfAbsent(t.get(0), x -> new PriorityQueue<>()).add(t.get(1));
        visit("JFK");
        return route;
    }

    private void visit(String airport) {
        PriorityQueue<String> out = next.get(airport);
        while (out != null && !out.isEmpty()) visit(out.poll());
        route.addFirst(airport);
    }
}""",
   "python": """class Solution:
    def findItinerary(self, tickets):
        out = {}
        for a, b in sorted(tickets, reverse=True):
            out.setdefault(a, []).append(b)
        route, stack = [], ["JFK"]
        while stack:
            while out.get(stack[-1]):
                stack.append(out[stack[-1]].pop())
            route.append(stack.pop())
        return route[::-1]""",
 },
 "wrong": {
   "note": "Always flies to the alphabetically smallest destination and never backs up, so "
           "it strands itself at a dead end with tickets still unused.",
   "java": """import java.util.*;

class Solution {
    public List<String> findItinerary(List<List<String>> tickets) {
        Map<String, PriorityQueue<String>> next = new HashMap<>();
        for (List<String> t : tickets)
            next.computeIfAbsent(t.get(0), x -> new PriorityQueue<>()).add(t.get(1));
        List<String> route = new ArrayList<>();
        String cur = "JFK";
        route.add(cur);
        while (next.containsKey(cur) && !next.get(cur).isEmpty()) {
            cur = next.get(cur).poll();
            route.add(cur);
        }
        return route;
    }
}""",
 },
 "slow": {
   "note": "Correct backtracking (smallest destination first, undo on a dead end), but a "
           "dead end found late makes it retry every order of the loops before it — "
           "exponential on the trap case.",
   "java": """import java.util.*;

class Solution {
    private final Map<String, List<String>> next = new HashMap<>();
    private final List<String> route = new ArrayList<>();
    private int total;

    public List<String> findItinerary(List<List<String>> tickets) {
        List<List<String>> sorted = new ArrayList<>(tickets);
        sorted.sort((a, b) -> a.get(1).compareTo(b.get(1)));
        for (List<String> t : sorted) next.computeIfAbsent(t.get(0), x -> new ArrayList<>()).add(t.get(1));
        total = tickets.size() + 1;
        route.add("JFK");
        dfs("JFK");
        return route;
    }

    private boolean dfs(String a) {
        if (route.size() == total) return true;
        List<String> out = next.get(a);
        if (out == null) return false;
        for (int i = 0; i < out.size(); i++) {
            String b = out.remove(i);
            route.add(b);
            if (dfs(b)) return true;
            route.remove(route.size() - 1);
            out.add(i, b);
        }
        return false;
    }
}""",
 },
}

M_MST = {
 "id": "min-cost-to-connect-all-points",
 "limits": {"points.length": [1, 1000], "points[i]": [-1000000, 1000000]},
 "story": {
   "title": "The Shelter Grid",
   "brief": "<p>Warning everyone is not the same as protecting them. On the Moon the "
            "colonists are digging shelters, and every shelter must be wired into one "
            "network — power, air, comms — so that any shelter can draw on any other.</p>"
            "<p>Cable runs along the survey grid, so joining shelters at "
            "<code>[x1, y1]</code> and <code>[x2, y2]</code> costs <code>|x1 - x2| + "
            "|y1 - y2|</code>. Every shelter must be connected to every other through "
            "<em>some</em> chain of cables. What is the cheapest total?</p>",
   "directive": "Return the minimum cost to connect all points.",
   "reward": "The cheapest network has no loops at all — one cable fewer than there are "
             "shelters. The engineers lay the first kilometre before the Council has finished "
             "reading the plan."
 },
 "spec": {
   "statement": "<p>You are given an array <code>points</code> representing integer "
                "coordinates of some points on a 2D-plane, where <code>points[i] = "
                "[x<sub>i</sub>, y<sub>i</sub>]</code>.</p>"
                "<p>The cost of connecting two points <code>[x<sub>i</sub>, y<sub>i</sub>]</code> "
                "and <code>[x<sub>j</sub>, y<sub>j</sub>]</code> is the <strong>manhattan "
                "distance</strong> between them: <code>|x<sub>i</sub> - x<sub>j</sub>| + "
                "|y<sub>i</sub> - y<sub>j</sub>|</code>, where <code>|val|</code> denotes the "
                "absolute value of <code>val</code>.</p>"
                "<p>Return <em>the minimum cost to make all points connected</em>. All points "
                "are connected if there is <strong>exactly one</strong> simple path between "
                "any two points.</p>",
   "examples": [
     {"input": "points = [[0,0],[2,2],[3,10],[5,2],[7,0]]", "output": "20",
      "explain": "Connect [0,0]-[2,2] (4), [2,2]-[5,2] (3), [5,2]-[7,0] (4) and [2,2]-[3,10] "
                 "(9). Every pair of points is then joined by exactly one path, for a total "
                 "of 20."},
     {"input": "points = [[3,12],[-2,5],[-4,1]]", "output": "18", "explain": None},
   ],
   "constraints": ["1 <= points.length <= 1000", "-10^6 <= x_i, y_i <= 10^6",
                   "All pairs (x_i, y_i) are distinct."],
 },
 "starters": {
   "java": "class Solution {\n    public int minCostConnectPoints(int[][] points) {\n        \n    }\n}",
   "python": "class Solution:\n    def minCostConnectPoints(self, points: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "minCostConnectPoints", "args": ["points"],
           "arg_types": {"points": "int[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 60}},
 "tests": [t({"points": p}, mst(p), vis) for p, vis in [
     (MST_EX1, True), (MST_EX2, True),
     ([[0, 0]], False),
     ([[0, 0], [1, 1], [1, 0], [-1, 1]], False),
     ([[-1000000, -1000000], [1000000, 1000000]], False),
     ([[0, 0], [10, 0], [0, 10], [10, 10], [5, 5]], False),
     ([[i * 7, 0] for i in range(30)], False),
     *[(distinct_points(n, lo, hi), False)
       for n, lo, hi in ((6, -10, 10), (12, -100, 100), (50, -1000, 1000), (200, -10**6, 10**6))],
     (distinct_points(1000, -10**6, 10**6), False),
     (distinct_points(1000, -100, 100), False),
     ([[i, (i * 7919) % 1000] for i in range(1000)], False),
 ]],
 "hints": [
   "You want the cheapest set of cables that connects everything: a <em>minimum spanning "
   "tree</em> of the complete graph whose edge weights are the Manhattan distances. It has "
   "exactly n - 1 edges.",
   "Prim's algorithm grows the tree from any point: repeatedly add the cheapest edge from "
   "the tree to a point not yet in it. Connecting each new point to its own nearest "
   "neighbour is <em>not</em> the same thing — the cheapest edge may start at a point "
   "added long ago.",
   "The graph is complete (n² / 2 edges), so the array version of Prim's is ideal: keep "
   "best[v] = cheapest known edge from the tree to v. Each round, pick the unused v with "
   "the smallest best[v], add it to the total, then update best[] from v. O(n²) time, O(n) "
   "space. (Kruskal or a heap-based Prim are O(n² log n) and also fine.)",
 ],
 "complexity": {"time": "O(n²)", "space": "O(n)"},
 "viz": "dijkstra", "viz_input": {"mode": "prim", "points": MST_EX1 + [[6, 7]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int minCostConnectPoints(int[][] points) {
        int n = points.length;
        int[] best = new int[n];
        boolean[] used = new boolean[n];
        Arrays.fill(best, Integer.MAX_VALUE);
        best[0] = 0;
        int total = 0;
        for (int round = 0; round < n; round++) {
            int u = -1;
            for (int v = 0; v < n; v++)
                if (!used[v] && (u == -1 || best[v] < best[u])) u = v;
            used[u] = true;
            total += best[u];
            for (int v = 0; v < n; v++) {
                if (used[v]) continue;
                int d = Math.abs(points[u][0] - points[v][0]) + Math.abs(points[u][1] - points[v][1]);
                if (d < best[v]) best[v] = d;
            }
        }
        return total;
    }
}""",
   "python": """class Solution:
    def minCostConnectPoints(self, points):
        n = len(points)
        best = [float("inf")] * n
        best[0] = 0
        left = set(range(n))
        total = 0
        while left:
            u = min(left, key=best.__getitem__)
            left.remove(u)
            total += best[u]
            ux, uy = points[u]
            for v in left:
                d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                if d < best[v]:
                    best[v] = d
        return total""",
 },
 "wrong": {
   "note": "Builds a chain: always connects the most recently added point to ITS nearest "
           "unconnected point, ignoring cheaper edges from points added earlier.",
   "java": """class Solution {
    public int minCostConnectPoints(int[][] points) {
        int n = points.length;
        boolean[] used = new boolean[n];
        used[0] = true;
        int cur = 0, total = 0;
        for (int round = 1; round < n; round++) {
            int pick = -1, bestD = Integer.MAX_VALUE;
            for (int v = 0; v < n; v++) {
                if (used[v]) continue;
                int d = Math.abs(points[cur][0] - points[v][0]) + Math.abs(points[cur][1] - points[v][1]);
                if (d < bestD) { bestD = d; pick = v; }
            }
            used[pick] = true;
            total += bestD;
            cur = pick;
        }
        return total;
    }
}""",
 }
}

M_SWIM = {
 "id": "swim-in-rising-water",
 "limits": {"grid.length": [1, 50], "grid[i]": [0, 2499]},
 "story": {
   "title": "Shields Rising",
   "brief": "<p>Fragments of the photoid's wake are already sweeping the outer system. "
            "Around the Jupiter yards, every sector has a deflector being raised, and each "
            "finishes at a different hour: a sector's value is the hour its shield is "
            "complete. No two finish at the same hour.</p>"
            "<p>A tug at the top-left sector must reach the bottom-right one. It moves "
            "between edge-adjacent sectors instantly, but only once <em>both</em> are "
            "shielded. At what earliest hour can the trip be made?</p>",
   "directive": "Return the least time until you can reach the bottom-right square.",
   "reward": "Hour sixteen. The tug goes through the moment the last shield on its route "
             "closes, hugging the outer ring the whole way — the long way round, which is "
             "the safe way."
 },
 "spec": {
   "statement": "<p>You are given an <code>n x n</code> integer matrix <code>grid</code> "
                "where each value <code>grid[i][j]</code> represents the elevation at that "
                "point <code>(i, j)</code>.</p>"
                "<p>The rain starts to fall. At time <code>t</code>, the depth of the water "
                "everywhere is <code>t</code>. You can swim from a square to another "
                "4-directionally adjacent square if and only if the elevation of both squares "
                "individually are at most <code>t</code>. You can swim infinite distances in "
                "zero time. Of course, you must stay within the boundaries of the grid during "
                "your swim.</p>"
                "<p>Return <em>the least time until you can reach the bottom right square</em> "
                "<code>(n - 1, n - 1)</code> <em>if you start at the top left square</em> "
                "<code>(0, 0)</code>.</p>",
   "examples": [
     {"input": "grid = [[0,2],[1,3]]", "output": "3",
      "explain": "At time 0 you are at (0, 0) and cannot go anywhere: both neighbours are "
                 "higher. You cannot reach (1, 1) until time 3, when the depth is 3 and "
                 "you can swim anywhere in the grid."},
     {"input": "grid = [[0,1,2,3,4],[24,23,22,21,5],[12,13,14,15,16],[11,17,18,19,20],[10,9,8,7,6]]",
      "output": "16",
      "explain": "The cheapest route goes all the way round the outside and through 16; at "
                 "any time below 16 the two corners are not connected."},
   ],
   "constraints": ["n == grid.length", "n == grid[i].length", "1 <= n <= 50",
                   "0 <= grid[i][j] < n^2", "Each value grid[i][j] is unique."],
 },
 "starters": {
   "java": "class Solution {\n    public int swimInWater(int[][] grid) {\n        \n    }\n}",
   "python": "class Solution:\n    def swimInWater(self, grid: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "swimInWater", "args": ["grid"],
           "arg_types": {"grid": "int[][]"}, "compare": "exact"},
 "tests": [t({"grid": g}, swim(g), vis) for g, vis in [
     ([[0, 2], [1, 3]], True), (SW_EX2, True),
     ([[0]], False), ([[3, 2], [0, 1]], False), ([[0, 3], [2, 1]], False),
     ([[0, 1, 2], [7, 8, 3], [6, 5, 4]], False),
     ([[0, 8, 7], [1, 6, 5], [2, 3, 4]], False),
     *[(perm_grid(n), False) for n in (3, 4, 5, 7, 10, 15, 25)],
     (perm_grid(50), False), (perm_grid(50), False),
     (spiral_grid(50), False), (snake_low(50), False), (snake_low(31), False),
 ]],
 "hints": [
   "The time a route needs is the <em>largest</em> elevation on it. So the question is: "
   "among all routes from corner to corner, which has the smallest maximum? That rules "
   "out moving only right and down — the best route can wind backwards.",
   "Dijkstra still works if a route's cost is its maximum instead of its sum: pop the "
   "cell with the smallest time-so-far from a min-heap; stepping to a neighbour costs "
   "max(time-so-far, its elevation). The first time you pop the target, that time is "
   "optimal.",
   "heap = [(grid[0][0], 0, 0)], seen = {(0, 0)}. Pop (t, r, c); if it is the target, return "
   "t; push each unseen neighbour as (max(t, grid[nr][nc]), nr, nc). O(n² log n). "
   "Alternatives: binary-search t and flood-fill, or add cells in increasing order with "
   "union-find until the corners join.",
 ],
 "complexity": {"time": "O(n² log n)", "space": "O(n²)"},
 "viz": "dijkstra", "viz_input": {"mode": "swim", "grid": SW_EX2},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int swimInWater(int[][] grid) {
        int n = grid.length;
        boolean[][] seen = new boolean[n][n];
        PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
        pq.add(new int[]{grid[0][0], 0, 0});
        seen[0][0] = true;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        while (true) {
            int[] cur = pq.poll();
            if (cur[1] == n - 1 && cur[2] == n - 1) return cur[0];
            for (int k = 0; k < 4; k++) {
                int r = cur[1] + dr[k], c = cur[2] + dc[k];
                if (r < 0 || c < 0 || r >= n || c >= n || seen[r][c]) continue;
                seen[r][c] = true;
                pq.add(new int[]{Math.max(cur[0], grid[r][c]), r, c});
            }
        }
    }
}""",
   "python": """import heapq


class Solution:
    def swimInWater(self, grid):
        n = len(grid)
        seen = {(0, 0)}
        heap = [(grid[0][0], 0, 0)]
        while True:
            t, r, c = heapq.heappop(heap)
            if r == c == n - 1:
                return t
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))""",
 },
 "wrong": {
   "note": "Treats it like Minimum Path Sum: a DP over right and down moves only, so a "
           "route that must wind back up or left is never considered.",
   "java": """class Solution {
    public int swimInWater(int[][] grid) {
        int n = grid.length;
        int[][] dp = new int[n][n];
        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++) {
                if (r == 0 && c == 0) { dp[r][c] = grid[0][0]; continue; }
                int from = Integer.MAX_VALUE;
                if (r > 0) from = Math.min(from, dp[r - 1][c]);
                if (c > 0) from = Math.min(from, dp[r][c - 1]);
                dp[r][c] = Math.max(from, grid[r][c]);
            }
        return dp[n - 1][n - 1];
    }
}""",
 },
}


def alien_tests(cases):
    return [t({"words": w}, alien(w), vis) for w, vis in cases]


def prefix_breaker(words):
    """Cut the list after a word of length >= 2 and follow it with its own prefix."""
    i = max(j for j in range(len(words) - 1) if len(words[j]) >= 2)
    return words[:i + 1] + [words[i][:-1]]


AL_EX1 = ["wrt", "wrf", "er", "ett", "rftt"]
AL_BIG = alien_words(100, LOWER, 10)
AL_LONG = alien_words(100, LOWER[:8], 100)

M_ALIEN = {
 "id": "alien-dictionary",
 "limits": {"words.length": [1, 100]},
 "story": {
   "title": "The Guidance Alphabet",
   "brief": "<p>A sensor platform near Saturn caught the photoid's guidance chatter as it "
            "passed: a list of words in an alphabet nobody has seen. The cryptographers are "
            "sure of one thing. The list is a sorted index — every word comes before the "
            "next in the sender's own alphabetical order.</p>"
            "<p>The letters look like English letters but sort in a different order. From "
            "the list alone, recover an order of all the letters that appear in it. If "
            "several orders fit, any of them will do. If the list cannot be sorted under "
            "<em>any</em> order, the platform garbled it: return <code>\"\"</code>.</p>",
   "directive": "Return the letters in the alien order, or \"\" if no order is possible.",
   "reward": "The alphabet unlocks the chatter, and the chatter is a list of course "
             "corrections. None of them bend towards the Sun."
 },
 "spec": {
   "statement": "<p>There is a new alien language that uses the English alphabet. However, "
                "the order of the letters is unknown to you.</p>"
                "<p>You are given a list of strings <code>words</code> from the alien "
                "language's dictionary. Now it is claimed that the strings in "
                "<code>words</code> are <strong>sorted lexicographically</strong> by the "
                "rules of this new language.</p>"
                "<p>If this claim is incorrect, and the given arrangement of strings in "
                "<code>words</code> cannot correspond to any order of letters, return "
                "<code>\"\"</code>.</p>"
                "<p>Otherwise, return <em>a string of the unique letters in the new alien "
                "language sorted in <strong>lexicographically increasing order</strong> by "
                "the new language's rules</em>. If there are multiple solutions, return "
                "<strong>any of them</strong>.</p>"
                "<p>A word that is a prefix of the word before it (e.g. <code>\"abc\"</code> "
                "followed by <code>\"ab\"</code>) can never be sorted correctly.</p>",
   "examples": [
     {"input": 'words = ["wrt","wrf","er","ett","rftt"]', "output": '"wertf"', "explain": None},
     {"input": 'words = ["z","x"]', "output": '"zx"', "explain": None},
     {"input": 'words = ["z","x","z"]', "output": '""',
      "explain": "The order is invalid, so return \"\"."},
   ],
   "constraints": ["1 <= words.length <= 100", "1 <= words[i].length <= 100",
                   "words[i] consists of only lowercase English letters."],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public String alienOrder(String[] words) {\n        \n    }\n}",
   "python": "class Solution:\n    def alienOrder(self, words: List[str]) -> str:\n        pass",
 },
 "judge": {"kind": "function", "entry": "alienOrder", "args": ["words"],
           "arg_types": {"words": "string[]"}, "compare": "custom:alien_order"},
 "tests": alien_tests([
     (AL_EX1, True), (["z", "x"], True), (["z", "x", "z"], True),
     (["abc", "ab"], False), (["ab", "abc"], False),
     (["z", "z"], False), (["a"], False), (["zyx"], False),
     (["ac", "ab", "zc", "zb"], False),
     (["wrt", "wrf", "er", "ett", "rftt", "rf"], False),
     (["a", "b", "ca", "cc"], False),
     (["baa", "abcd", "abca", "cab", "cad"], False),
     (["caa", "aaa", "aab"], False),
     (list(reversed(LOWER)), False),
     ([c * 2 for c in "qwertyuiopasdfghjklzxcvbnm"], False),
     *[(alien_words(n, LOWER[:k], L), False) for n, k, L in ((8, 4, 3), (20, 6, 4), (40, 10, 6))],
     (AL_BIG, False), (AL_LONG, False),
     (alien_broken(alien_words(30, LOWER[:5], 4)), False),
     (alien_broken(alien_words(60, LOWER[:12], 5)), False),
     (prefix_breaker(AL_BIG), False),
 ]),
 "hints": [
   "Compare each word only with the next one. The first position where they differ gives "
   "one fact: that letter of the first word comes before that letter of the second. "
   "Nothing after that position says anything.",
   "Those facts are directed edges between letters; a valid alphabet is a topological "
   "order of that graph (include every letter that appears, even ones with no edges). A "
   "cycle means no order exists. And watch the one case with no differing position: if "
   "the first word is longer and the second is its prefix, the list is invalid.",
   "Build edges from adjacent pairs (return \"\" on the prefix case), then Kahn's algorithm: "
   "queue the letters with in-degree 0, pop, append, decrement. If you output fewer letters "
   "than appear, there was a cycle: return \"\". O(total characters).",
 ],
 "complexity": {"time": "O(C) where C is the total number of characters",
                "space": "O(1) — at most 26 letters and 26² edges"},
 "viz": "dijkstra", "viz_input": {"mode": "alien", "words": AL_EX1},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public String alienOrder(String[] words) {
        boolean[] present = new boolean[26];
        boolean[][] edge = new boolean[26][26];
        int[] indeg = new int[26];
        for (String w : words) for (char c : w.toCharArray()) present[c - 'a'] = true;
        for (int i = 0; i + 1 < words.length; i++) {
            String a = words[i], b = words[i + 1];
            int len = Math.min(a.length(), b.length()), j = 0;
            while (j < len && a.charAt(j) == b.charAt(j)) j++;
            if (j == len) {
                if (a.length() > b.length()) return "";
                continue;
            }
            int x = a.charAt(j) - 'a', y = b.charAt(j) - 'a';
            if (!edge[x][y]) {
                edge[x][y] = true;
                indeg[y]++;
            }
        }
        Deque<Integer> q = new ArrayDeque<>();
        int letters = 0;
        for (int c = 0; c < 26; c++) {
            if (!present[c]) continue;
            letters++;
            if (indeg[c] == 0) q.add(c);
        }
        StringBuilder out = new StringBuilder();
        while (!q.isEmpty()) {
            int c = q.poll();
            out.append((char) ('a' + c));
            for (int d = 0; d < 26; d++)
                if (edge[c][d] && --indeg[d] == 0) q.add(d);
        }
        return out.length() == letters ? out.toString() : "";
    }
}""",
   "python": """class Solution:
    def alienOrder(self, words):
        after = {c: set() for w in words for c in w}
        for a, b in zip(words, words[1:]):
            n = min(len(a), len(b))
            if len(a) > len(b) and a[:n] == b[:n]:
                return ""
            for j in range(n):
                if a[j] != b[j]:
                    after[a[j]].add(b[j])
                    break
        state, out = {}, []  # state: False = on the current path, True = finished

        def dfs(c):
            if c in state:
                return state[c]
            state[c] = False
            for d in after[c]:
                if dfs(d) is False:
                    return False
            state[c] = True
            out.append(c)
            return True

        for c in after:
            if dfs(c) is False:
                return ""
        return "".join(reversed(out))""",
 },
 "wrong": {
   "note": "Never checks the prefix rule, so [\"abc\", \"ab\"] — which no alphabet can sort — "
           "gets an order instead of \"\".",
   "java": """import java.util.*;

class Solution {
    public String alienOrder(String[] words) {
        boolean[] present = new boolean[26];
        boolean[][] edge = new boolean[26][26];
        int[] indeg = new int[26];
        for (String w : words) for (char c : w.toCharArray()) present[c - 'a'] = true;
        for (int i = 0; i + 1 < words.length; i++) {
            String a = words[i], b = words[i + 1];
            int len = Math.min(a.length(), b.length()), j = 0;
            while (j < len && a.charAt(j) == b.charAt(j)) j++;
            if (j == len) continue;
            int x = a.charAt(j) - 'a', y = b.charAt(j) - 'a';
            if (!edge[x][y]) {
                edge[x][y] = true;
                indeg[y]++;
            }
        }
        Deque<Integer> q = new ArrayDeque<>();
        int letters = 0;
        for (int c = 0; c < 26; c++) {
            if (!present[c]) continue;
            letters++;
            if (indeg[c] == 0) q.add(c);
        }
        StringBuilder out = new StringBuilder();
        while (!q.isEmpty()) {
            int c = q.poll();
            out.append((char) ('a' + c));
            for (int d = 0; d < 26; d++)
                if (edge[c][d] && --indeg[d] == 0) q.add(d);
        }
        return out.length() == letters ? out.toString() : "";
    }
}""",
 },
}

M_FLIGHTS = {
 "id": "cheapest-flights-within-k-stops",
 "limits": {"n": [1, 100], "flights.length": [0, 4950], "flights[i]": [0, 10000],
            "src": [0, 99], "dst": [0, 99], "k": [0, 99]},
 "story": {
   "title": "The Reactor Budget",
   "brief": "<p>The photoid's course is known now, and so is the list of stations that lie "
            "near it. Each must be evacuated by shuttles that hop from station to station. "
            "Every hop costs fuel, and a shuttle's reactor can only be restarted so many "
            "times: at most <code>k</code> intermediate stops between origin and "
            "destination.</p>"
            "<p>There are <code>n</code> stations, <code>0</code> to <code>n - 1</code>. A "
            "flight <code>[from, to, price]</code> is a one-way hop costing "
            "<code>price</code>. Find the cheapest route from <code>src</code> to "
            "<code>dst</code> with at most <code>k</code> stops, or <code>-1</code> if "
            "there is none.</p>",
   "directive": "Return the cheapest price from src to dst with at most k stops, or -1.",
   "reward": "Every station has a route inside its reactor budget. The cheapest of them "
             "takes three stops where a direct hop was on offer — the direct hop would have "
             "burned twice the fuel."
 },
 "spec": {
   "statement": "<p>There are <code>n</code> cities connected by some number of flights. You "
                "are given an array <code>flights</code> where <code>flights[i] = "
                "[from<sub>i</sub>, to<sub>i</sub>, price<sub>i</sub>]</code> indicates that "
                "there is a flight from city <code>from<sub>i</sub></code> to city "
                "<code>to<sub>i</sub></code> with cost <code>price<sub>i</sub></code>.</p>"
                "<p>You are also given three integers <code>src</code>, <code>dst</code>, and "
                "<code>k</code>, return <em><strong>the cheapest price</strong> from</em> "
                "<code>src</code> <em>to</em> <code>dst</code> <em>with at most</em> "
                "<code>k</code> <em>stops</em>. If there is no such route, return "
                "<code>-1</code>.</p>",
   "examples": [
     {"input": "n = 4, flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], src = 0, dst = 3, k = 1",
      "output": "700",
      "explain": "The optimal path with at most 1 stop from city 0 to 3 is 0 -> 1 -> 3, "
                 "costing 100 + 600 = 700. The path 0 -> 1 -> 2 -> 3 is cheaper but is "
                 "invalid because it uses 2 stops."},
     {"input": "n = 3, flights = [[0,1,100],[1,2,100],[0,2,500]], src = 0, dst = 2, k = 1",
      "output": "200", "explain": "0 -> 1 -> 2 costs 100 + 100 = 200."},
     {"input": "n = 3, flights = [[0,1,100],[1,2,100],[0,2,500]], src = 0, dst = 2, k = 0",
      "output": "500", "explain": "With no stops allowed, only the direct flight 0 -> 2 (500) counts."},
   ],
   "constraints": ["1 <= n <= 100", "0 <= flights.length <= (n * (n - 1) / 2)",
                   "flights[i].length == 3", "0 <= from_i, to_i < n", "from_i != to_i",
                   "1 <= price_i <= 10^4", "There will not be any multiple flights between two cities.",
                   "0 <= src, dst, k < n", "src != dst"],
 },
 "starters": {
   "java": "class Solution {\n    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findCheapestPrice", "args": ["n", "flights", "src", "dst", "k"],
           "arg_types": {"n": "int", "flights": "int[][]", "src": "int", "dst": "int", "k": "int"},
           "compare": "exact", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 500, "python": 5000}},
 "tests": fl_tests([
     (FL_EX1, True), (FL_EX2, True), (FL_EX3, True),
     ((3, [[0, 1, 100]], 0, 2, 1), False),
     ((2, [], 0, 1, 0), False),
     ((4, [[0, 1, 1], [0, 2, 5], [1, 2, 1], [2, 3, 1]], 0, 3, 1), False),
     ((5, [[4, 1, 1], [1, 2, 3], [0, 3, 2], [0, 4, 10], [3, 1, 1], [1, 4, 3]], 2, 1, 1), False),
     (fl_chain_trap(10), False),
     *[((n, flight_graph(n, m), *rng.sample(range(n), 2), k), False)
       for n, m, k in ((6, 12, 1), (10, 30, 2), (20, 120, 3), (30, 300, 0), (50, 600, 4))],
     (fl_chain_trap(100), False),
     ((100, FL_DENSE, 0, 99, 5), False),
     ((100, FL_DENSE, 3, 42, 99), False),
     ((100, flight_graph(100, 4950, 1, 3), 7, 77, 8), False),
 ]),
 "hints": [
   "A stop limit breaks plain Dijkstra: the cheapest way to reach a city might use too "
   "many stops, and a dearer way with fewer stops may be the one that can still continue. "
   "Exploring every route within k stops is exponential.",
   "Bellman-Ford fits exactly: after round i of relaxing every flight, price[v] is the "
   "cheapest cost using at most i flights. At most k stops means at most k + 1 flights, so "
   "run k + 1 rounds.",
   "Each round must read last round's prices and write into a COPY: next = price.clone(); "
   "for each [a, b, p]: next[b] = min(next[b], price[a] + p); then price = next. Relaxing in "
   "place would let one round chain several flights. O(k · E).",
 ],
 "complexity": {"time": "O(k · E)", "space": "O(n)"},
 "viz": "dijkstra", "viz_input": {"mode": "flights", "n": 4, "src": 0, "dst": 3, "k": 1,
                                  "flights": FL_EX1[1]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        int[] price = new int[n];
        Arrays.fill(price, Integer.MAX_VALUE);
        price[src] = 0;
        for (int round = 0; round <= k; round++) {
            int[] next = price.clone();
            for (int[] f : flights) {
                if (price[f[0]] == Integer.MAX_VALUE) continue;
                next[f[1]] = Math.min(next[f[1]], price[f[0]] + f[2]);
            }
            price = next;
        }
        return price[dst] == Integer.MAX_VALUE ? -1 : price[dst];
    }
}""",
   "python": """class Solution:
    def findCheapestPrice(self, n, flights, src, dst, k):
        price = [float("inf")] * n
        price[src] = 0
        for _ in range(k + 1):
            nxt = price[:]
            for a, b, p in flights:
                if price[a] + p < nxt[b]:
                    nxt[b] = price[a] + p
            price = nxt
        return -1 if price[dst] == float("inf") else price[dst]""",
 },
 "wrong": {
   "note": "Bellman-Ford relaxing IN PLACE: a price set earlier in the same round is reused "
           "at once, so one round can chain several flights and break the stop limit.",
   "java": """import java.util.*;

class Solution {
    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        int[] price = new int[n];
        Arrays.fill(price, Integer.MAX_VALUE);
        price[src] = 0;
        for (int round = 0; round <= k; round++)
            for (int[] f : flights) {
                if (price[f[0]] == Integer.MAX_VALUE) continue;
                price[f[1]] = Math.min(price[f[1]], price[f[0]] + f[2]);
            }
        return price[dst] == Integer.MAX_VALUE ? -1 : price[dst];
    }
}""",
 },
 "slow": {
   "note": "Correct, but tries every route with at most k stops depth-first — exponential "
           "on a dense network.",
   "java": """import java.util.*;

class Solution {
    private List<List<int[]>> out;
    private int best = Integer.MAX_VALUE, dst;

    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        out = new ArrayList<>();
        for (int i = 0; i < n; i++) out.add(new ArrayList<>());
        for (int[] f : flights) out.get(f[0]).add(new int[]{f[1], f[2]});
        this.dst = dst;
        go(src, 0, k + 1);
        return best == Integer.MAX_VALUE ? -1 : best;
    }

    private void go(int u, int cost, int flightsLeft) {
        if (u == dst) {
            best = Math.min(best, cost);
            return;
        }
        if (flightsLeft == 0) return;
        for (int[] e : out.get(u)) go(e[0], cost + e[1], flightsLeft - 1);
    }
}""",
 },
}


MISSIONS = [M_DELAY, M_ITINERARY, M_MST, M_SWIM, M_ALIEN, M_FLIGHTS]

CINEMATIC = {
 "codename": "STRIKE ROUTES",
 "title": "End of Chapter Twelve",
 "text": "The photoid never comes near the Sun.\n\n"
         "Its guidance chatter said so, and its course bore it out: it threads between "
         "the stars along the route the alien alphabet spelled, and it strikes the star at "
         "the far end of the wake — the origin itself. The flash will not reach Earth for "
         "years, but the telescopes already know what they will see. A sun torn open. "
         "Whoever lived there has been cleaned away for the crime of having been seen.\n\n"
         "The Council is silent for a long time.\n\n"
         "Then the Director speaks. Hiding has not saved anyone; the chart is proof of that. "
         "If someone out there is going to learn who we are, it should be because we chose "
         "to tell them. Something has to go out to meet the fleet that cleans — small, light, "
         "and as fast as anything humans can build.\n\n"
         "There is a design. It needs a sail, a probe barely heavier than a person, and a "
         "thousand nuclear charges laid along its path, each detonating at exactly the right "
         "moment behind it."
}

if __name__ == "__main__":
    apply(12, MISSIONS, cinematic=CINEMATIC)
