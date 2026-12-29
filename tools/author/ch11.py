#!/usr/bin/env python3
"""Chapter 11 — CURVATURE WAKE, all 13 missions (Graphs).

Every expected output comes from a solver that is first cross-checked against an
independent brute force on random small inputs: union-find against flood fill,
multi-source BFS against one search per cell, Kahn's algorithm against a
three-colour DFS, and BFS over word buckets against BFS over an explicit
pairwise graph.

Determinism: all randomness flows from one seeded Random, and no test data is
built by iterating a set (set order follows per-process hash randomisation).
"""
import itertools
import random
import string
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(11)
LOWER = string.ascii_lowercase
INF = 2147483647
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# =============================================================== grid solvers

def _neighbours(r, c, R, C):
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C:
            yield nr, nc


def component_sizes(is_land):
    """Sizes of 4-connected components of True cells, by iterative BFS."""
    R, C = len(is_land), len(is_land[0])
    seen = [[False] * C for _ in range(R)]
    sizes = []
    for r in range(R):
        for c in range(C):
            if is_land[r][c] and not seen[r][c]:
                seen[r][c] = True
                q, n = deque([(r, c)]), 0
                while q:
                    cr, cc = q.popleft()
                    n += 1
                    for nr, nc in _neighbours(cr, cc, R, C):
                        if is_land[nr][nc] and not seen[nr][nc]:
                            seen[nr][nc] = True
                            q.append((nr, nc))
                sizes.append(n)
    return sizes


def component_sizes_uf(is_land):
    """Brute force: union-find over every land cell, joining right/down pairs."""
    R, C = len(is_land), len(is_land[0])
    parent = list(range(R * C))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for r in range(R):
        for c in range(C):
            if not is_land[r][c]:
                continue
            for nr, nc in ((r + 1, c), (r, c + 1)):
                if nr < R and nc < C and is_land[nr][nc]:
                    a, b = find(r * C + c), find(nr * C + nc)
                    if a != b:
                        parent[a] = b
    count = {}
    for r in range(R):
        for c in range(C):
            if is_land[r][c]:
                k = find(r * C + c)
                count[k] = count.get(k, 0) + 1
    return sorted(count.values())


def num_islands(grid):
    return len(component_sizes([[x == "1" for x in row] for row in grid]))


def max_area(grid):
    return max(component_sizes([[x == 1 for x in row] for row in grid]), default=0)


def walls_gates(rooms):
    R, C = len(rooms), len(rooms[0])
    out = [row[:] for row in rooms]
    q = deque((r, c) for r in range(R) for c in range(C) if out[r][c] == 0)
    while q:
        r, c = q.popleft()
        for nr, nc in _neighbours(r, c, R, C):
            if out[nr][nc] == INF:
                out[nr][nc] = out[r][c] + 1
                q.append((nr, nc))
    return out


def walls_gates_brute(rooms):
    """One BFS per empty room, stopping at the first gate it reaches."""
    R, C = len(rooms), len(rooms[0])
    out = [row[:] for row in rooms]
    for r in range(R):
        for c in range(C):
            if rooms[r][c] != INF:
                continue
            seen = {(r, c)}
            q = deque([(r, c, 0)])
            while q:
                cr, cc, d = q.popleft()
                if rooms[cr][cc] == 0:
                    out[r][c] = d
                    break
                for nr, nc in _neighbours(cr, cc, R, C):
                    if rooms[nr][nc] != -1 and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        q.append((nr, nc, d + 1))
    return out


def oranges(grid):
    R, C = len(grid), len(grid[0])
    g = [row[:] for row in grid]
    q = deque((r, c) for r in range(R) for c in range(C) if g[r][c] == 2)
    fresh = sum(row.count(1) for row in g)
    minutes = 0
    while q and fresh:
        for _ in range(len(q)):
            r, c = q.popleft()
            for nr, nc in _neighbours(r, c, R, C):
                if g[nr][nc] == 1:
                    g[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
        minutes += 1
    return -1 if fresh else minutes


def oranges_brute(grid):
    """Simulate whole minutes until nothing changes."""
    g = [row[:] for row in grid]
    R, C = len(g), len(g[0])
    minutes = 0
    while True:
        nxt = [row[:] for row in g]
        changed = False
        for r in range(R):
            for c in range(C):
                if g[r][c] == 1 and any(g[nr][nc] == 2 for nr, nc in _neighbours(r, c, R, C)):
                    nxt[r][c] = 2
                    changed = True
        if not changed:
            break
        g = nxt
        minutes += 1
    return -1 if any(1 in row for row in g) else minutes


def pacific_atlantic(h):
    R, C = len(h), len(h[0])

    def flood(starts):
        seen = [[False] * C for _ in range(R)]
        q = deque()
        for r, c in starts:
            if not seen[r][c]:
                seen[r][c] = True
                q.append((r, c))
        while q:
            r, c = q.popleft()
            for nr, nc in _neighbours(r, c, R, C):
                if not seen[nr][nc] and h[nr][nc] >= h[r][c]:
                    seen[nr][nc] = True
                    q.append((nr, nc))
        return seen

    pac = flood([(0, c) for c in range(C)] + [(r, 0) for r in range(R)])
    atl = flood([(R - 1, c) for c in range(C)] + [(r, C - 1) for r in range(R)])
    return [[r, c] for r in range(R) for c in range(C) if pac[r][c] and atl[r][c]]


def pacific_atlantic_brute(h):
    """From every cell, walk downhill (or level) and see which edges it touches."""
    R, C = len(h), len(h[0])
    out = []
    for r in range(R):
        for c in range(C):
            seen = {(r, c)}
            q = deque([(r, c)])
            pac = atl = False
            while q:
                cr, cc = q.popleft()
                pac |= cr == 0 or cc == 0
                atl |= cr == R - 1 or cc == C - 1
                for nr, nc in _neighbours(cr, cc, R, C):
                    if (nr, nc) not in seen and h[nr][nc] <= h[cr][cc]:
                        seen.add((nr, nc))
                        q.append((nr, nc))
            if pac and atl:
                out.append([r, c])
    return out


def surrounded(board):
    R, C = len(board), len(board[0])
    safe = [[False] * C for _ in range(R)]
    q = deque()
    for r in range(R):
        for c in range(C):
            if (r in (0, R - 1) or c in (0, C - 1)) and board[r][c] == "O":
                safe[r][c] = True
                q.append((r, c))
    while q:
        r, c = q.popleft()
        for nr, nc in _neighbours(r, c, R, C):
            if board[nr][nc] == "O" and not safe[nr][nc]:
                safe[nr][nc] = True
                q.append((nr, nc))
    return [["O" if safe[r][c] else "X" for c in range(C)] for r in range(R)]


def surrounded_brute(board):
    """Flood each 'O' region and flip it only if no cell lies on the border."""
    R, C = len(board), len(board[0])
    out = [row[:] for row in board]
    done = set()
    for r in range(R):
        for c in range(C):
            if board[r][c] != "O" or (r, c) in done:
                continue
            region, q = [(r, c)], deque([(r, c)])
            done.add((r, c))
            while q:
                cr, cc = q.popleft()
                for nr, nc in _neighbours(cr, cc, R, C):
                    if board[nr][nc] == "O" and (nr, nc) not in done:
                        done.add((nr, nc))
                        region.append((nr, nc))
                        q.append((nr, nc))
            if not any(x in (0, R - 1) or y in (0, C - 1) for x, y in region):
                for x, y in region:
                    out[x][y] = "X"
    return out


# ============================================================== graph solvers

def kahn(n, pre):
    """Course order (prerequisite first) or [] when there is a cycle."""
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in pre:
        adj[b].append(a)
        indeg[a] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        x = q.popleft()
        order.append(x)
        for y in adj[x]:
            indeg[y] -= 1
            if indeg[y] == 0:
                q.append(y)
    return order if len(order) == n else []


def has_cycle_dfs(n, pre):
    """Brute force: iterative three-colour DFS over a -> b (course -> prerequisite)."""
    adj = [[] for _ in range(n)]
    for a, b in pre:
        adj[a].append(b)
    color = [0] * n
    for s in range(n):
        if color[s]:
            continue
        stack = [(s, 0)]
        color[s] = 1
        while stack:
            x, i = stack[-1]
            if i < len(adj[x]):
                stack[-1] = (x, i + 1)
                y = adj[x][i]
                if color[y] == 1:
                    return True
                if color[y] == 0:
                    color[y] = 1
                    stack.append((y, 0))
            else:
                color[x] = 2
                stack.pop()
    return False


def order_ok(n, pre, order):
    if sorted(order) != list(range(n)):
        return False
    pos = {v: i for i, v in enumerate(order)}
    return all(pos[b] < pos[a] for a, b in pre)


def uf_components(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    comps, cycle = n, False
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            cycle = True
        else:
            parent[ra] = rb
            comps -= 1
    return comps, cycle


def bfs_components(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen = [False] * n
    comps = 0
    for s in range(n):
        if seen[s]:
            continue
        comps += 1
        seen[s] = True
        q = deque([s])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if not seen[y]:
                    seen[y] = True
                    q.append(y)
    return comps


def valid_tree(n, edges):
    comps, cycle = uf_components(n, edges)
    return comps == 1 and not cycle


def valid_tree_brute(n, edges):
    """Undirected DFS with parent tracking for cycles, then a reachability count."""
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen = [False] * n
    stack = [(0, -1)]
    seen[0] = True
    while stack:
        x, par = stack.pop()
        for y in adj[x]:
            if y == par:
                continue
            if seen[y]:
                return False
            seen[y] = True
            stack.append((y, x))
    return all(seen)


def redundant(edges):
    n = len(edges)
    parent = list(range(n + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return [a, b]
        parent[ra] = rb
    raise AssertionError("no redundant edge")


def redundant_brute(edges):
    """Try removing edges from the last one back; the first removal leaving a tree wins."""
    n = len(edges)
    for i in range(n - 1, -1, -1):
        rest = [(a - 1, b - 1) for j, (a, b) in enumerate(edges) if j != i]
        if bfs_components(n, rest) == 1:
            return list(edges[i])
    raise AssertionError("no redundant edge")


def ladder(begin, end, words):
    wordset = dict.fromkeys(words)
    if end not in wordset:
        return 0
    buckets = {}
    for w in list(words) + [begin]:
        for i in range(len(w)):
            buckets.setdefault(w[:i] + "*" + w[i + 1:], []).append(w)
    seen = {begin: 1}
    q = deque([begin])
    while q:
        w = q.popleft()
        if w == end:
            return seen[w]
        for i in range(len(w)):
            for x in buckets[w[:i] + "*" + w[i + 1:]]:
                if x not in seen:
                    seen[x] = seen[w] + 1
                    q.append(x)
    return 0


def ladder_brute(begin, end, words):
    nodes = [begin] + [w for w in words if w != begin]
    idx = {w: i for i, w in enumerate(nodes)}
    if end not in idx or end == begin:
        return 0
    one = lambda a, b: sum(x != y for x, y in zip(a, b)) == 1
    dist = {0: 1}
    q = deque([0])
    while q:
        i = q.popleft()
        for j in range(1, len(nodes)):
            if j not in dist and one(nodes[i], nodes[j]):
                dist[j] = dist[i] + 1
                q.append(j)
    return dist.get(idx[end], 0)


# ================================================================ generators

def rgrid(R, C, p, on, off):
    return [[on if rng.random() < p else off for _ in range(C)] for _ in range(R)]


def snake(R, C, on, off):
    """One island that winds through every other row: long, thin, deep to DFS."""
    g = [[off] * C for _ in range(R)]
    for r in range(0, R, 2):
        for c in range(C):
            g[r][c] = on
        if r + 1 < R:
            g[r + 1][C - 1 if (r // 2) % 2 == 0 else 0] = on
    return g


def checker(R, C, on, off):
    return [[on if (r + c) % 2 == 0 else off for c in range(C)] for r in range(R)]


def spiral_cells(R, C):
    """Cells of an R x C grid in clockwise spiral order from the top-left."""
    top, bot, left, right = 0, R - 1, 0, C - 1
    out = []
    while top <= bot and left <= right:
        out += [(top, c) for c in range(left, right + 1)]
        out += [(r, right) for r in range(top + 1, bot + 1)]
        if top < bot:
            out += [(bot, c) for c in range(right - 1, left - 1, -1)]
        if left < right:
            out += [(r, left) for r in range(bot - 1, top, -1)]
        top, bot, left, right = top + 1, bot - 1, left + 1, right - 1
    return out


def connected_graph(n, extra):
    """Random connected undirected graph on 1..n as LeetCode's adjacency list."""
    if n == 0:
        return []
    order = list(range(1, n + 1))
    rng.shuffle(order)
    edges = {}
    for i in range(1, n):
        a, b = order[i], order[rng.randrange(i)]
        edges[(min(a, b), max(a, b))] = None
    tries = 0
    while extra > 0 and tries < 20 * n * n:
        tries += 1
        a, b = rng.randint(1, n), rng.randint(1, n)
        if a != b and (min(a, b), max(a, b)) not in edges:
            edges[(min(a, b), max(a, b))] = None
            extra -= 1
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a - 1].append(b)
        adj[b - 1].append(a)
    for row in adj:
        rng.shuffle(row)
    return adj


def complete_graph(n):
    return [[j for j in range(1, n + 1) if j != i] for i in range(1, n + 1)]


def random_dag(n, m):
    """m distinct [a, b] pairs where b must come before a, over a hidden order."""
    order = list(range(n))
    rng.shuffle(order)
    rank = {v: i for i, v in enumerate(order)}
    pairs = {}
    limit = n * (n - 1) // 2
    m = min(m, limit)
    while len(pairs) < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a == b:
            continue
        if rank[a] < rank[b]:
            a, b = b, a
        pairs[(a, b)] = None
    return [list(p) for p in pairs]


def layered(n, width):
    """Layers of `width` courses; every course needs every course of the layer above.

    Acyclic, but the number of prerequisite PATHS doubles (for width 2) per layer,
    which is what exposes a DFS that forgets courses it already cleared."""
    pre = []
    for i in range(width, n):
        layer = i // width
        for j in range((layer - 1) * width, layer * width):
            pre.append([i, j])
    return pre


def tree_edges(n, base=0):
    """Random tree on n nodes as undirected edges, labels shifted by base."""
    order = list(range(n))
    rng.shuffle(order)
    edges = []
    for i in range(1, n):
        a, b = order[i], order[rng.randrange(i)]
        edges.append([a + base, b + base])
    rng.shuffle(edges)
    return edges


def edge_key(a, b):
    return (min(a, b), max(a, b))


def add_random_edges(n, edges, k, base=0):
    have = {edge_key(a, b): None for a, b in edges}
    out = [e[:] for e in edges]
    while k > 0:
        a, b = rng.randrange(n) + base, rng.randrange(n) + base
        if a != b and edge_key(a, b) not in have:
            have[edge_key(a, b)] = None
            out.append([a, b])
            k -= 1
    return out


def redundant_case(n):
    """A tree on 1..n plus one extra edge, written ai < bi, in random order."""
    edges = [sorted(e) for e in tree_edges(n, base=1)]
    edges = add_random_edges(n, edges, 1, base=1)
    edges = [sorted(e) for e in edges]
    rng.shuffle(edges)
    return edges


def words_over(n, alpha, L):
    seen = {}
    cap = len(alpha) ** L
    n = min(n, cap)
    while len(seen) < n:
        seen.setdefault("".join(rng.choice(alpha) for _ in range(L)), None)
    return list(seen)


def ladder_case(n, alpha, L):
    """Random begin word plus a word list holding at least one other word as end."""
    words = words_over(n, alpha, L)
    begin = "".join(rng.choice(alpha) for _ in range(L))
    others = [w for w in words if w != begin]
    if not others:
        while True:
            w = "".join(rng.choice(alpha) for _ in range(L))
            if w != begin:
                break
        words.append(w)
        others = [w]
    return begin, rng.choice(others), words


# ============================================================= self-checks

def _selfcheck():
    for _ in range(400):
        R, C = rng.randint(1, 7), rng.randint(1, 7)
        land = rgrid(R, C, rng.random(), True, False)
        assert sorted(component_sizes(land)) == component_sizes_uf(land)

        rooms = [[rng.choice([-1, 0, INF, INF, INF]) for _ in range(C)] for _ in range(R)]
        assert walls_gates(rooms) == walls_gates_brute(rooms)

        g = [[rng.choice([0, 1, 1, 2]) for _ in range(C)] for _ in range(R)]
        assert oranges(g) == oranges_brute(g)

        h = [[rng.randint(0, rng.choice([2, 5, 100])) for _ in range(C)] for _ in range(R)]
        assert pacific_atlantic(h) == pacific_atlantic_brute(h)

        b = rgrid(R, C, rng.random(), "O", "X")
        assert surrounded(b) == surrounded_brute(b)

        n = rng.randint(1, 9)
        pre = random_dag(n, rng.randint(0, n * 2))
        if rng.random() < 0.5 and n > 1:
            a, b2 = rng.sample(range(n), 2)
            if [a, b2] not in pre:
                pre.append([a, b2])
        order = kahn(n, pre)
        assert (order == []) == has_cycle_dfs(n, pre)
        assert order == [] or order_ok(n, pre, order)

        es = tree_edges(n) if rng.random() < 0.5 else []
        es = add_random_edges(n, es, rng.randint(0, min(3, n * (n - 1) // 2 - len(es))))
        assert valid_tree(n, es) == valid_tree_brute(n, es)
        assert uf_components(n, es)[0] == bfs_components(n, es)

        m = rng.randint(3, 9)
        rc = redundant_case(m)
        assert redundant(rc) == redundant_brute(rc)

        L = rng.randint(1, 4)
        alpha = LOWER[:rng.randint(2, 4)]
        bw, ew, ws = ladder_case(rng.randint(1, 30), alpha, L)
        if rng.random() < 0.3:
            ws = [w for w in ws if w != ew]
        assert ladder(bw, ew, ws) == ladder_brute(bw, ew, ws), (bw, ew, ws)
    print("self-checks ok")


_selfcheck()


# ================================================================ test data

def cgrid(rows):
    """Rows written as strings ("11010") -> LeetCode char grid."""
    return [list(r) for r in rows]


ISL_EX1 = cgrid(["11110", "11010", "11000", "00000"])
ISL_EX2 = cgrid(["11000", "11000", "00100", "00011"])
ISL_ALL = [["1"] * 300 for _ in range(300)]
ISL_CHECK = checker(300, 300, "1", "0")
ISL_RAND = rgrid(300, 300, 0.55, "1", "0")
ISL_SNAKE = snake(300, 300, "1", "0")

AREA_EX1 = [[0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0],
            [0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0],
            [0, 1, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0]]

CLONE_EX1 = [[2, 4], [1, 3], [2, 4], [1, 3]]

WG_EX1 = [[INF, -1, 0, INF], [INF, INF, INF, -1], [INF, -1, INF, -1], [0, -1, INF, INF]]


def wg_corner(R, C, wall_p):
    g = [[-1 if rng.random() < wall_p else INF for _ in range(C)] for _ in range(R)]
    g[0][0] = 0
    return g


def wg_random(R, C, gate_p, wall_p):
    g = []
    for _ in range(R):
        row = []
        for _ in range(C):
            x = rng.random()
            row.append(0 if x < gate_p else -1 if x < gate_p + wall_p else INF)
        g.append(row)
    return g


WG_CORNER = wg_corner(250, 250, 0.2)
WG_FOUR = [[INF] * 250 for _ in range(250)]
for _r, _c in ((0, 0), (0, 249), (249, 0), (249, 249)):
    WG_FOUR[_r][_c] = 0
WG_SNAKE = snake(121, 121, INF, -1)
WG_SNAKE[0][0] = 0


def grid_tests(cases, solve, key):
    return [t({key: g}, solve(g), vis) for g, vis in cases]


# ================================================================== missions

M_ISLANDS = {
 "id": "number-of-islands",
 "limits": {"grid.length": [1, 300]},
 "story": {
   "title": "Scar Census",
   "brief": "<p>The table on the seed bank's hull is a chart, and the first thing the "
            "Deep Sky Mapping section does is lay it out as a grid of sky sectors. A sector "
            "marked <code>'1'</code> is scarred: something bent space there to move, and "
            "the vacuum never healed. A <code>'0'</code> is clean space.</p>"
            "<p>A ship's wake is one unbroken scar. Scarred sectors that touch along an "
            "edge belong to the same wake; sectors that only touch at a corner do not. "
            "Before anyone asks whose wakes these are, the Director wants a number: how "
            "many separate wakes are on the chart?</p>",
   "directive": "Count the islands of '1's, joined horizontally or vertically.",
   "reward": "Forty-one separate wakes in one small corner of the sky. The Director had "
             "expected three. Somebody has been very busy out there for a very long time."
 },
 "spec": {
   "statement": "<p>Given an <code>m x n</code> 2D binary grid <code>grid</code> which "
                "represents a map of <code>'1'</code>s (land) and <code>'0'</code>s "
                "(water), return <em>the number of islands</em>.</p>"
                "<p>An <strong>island</strong> is surrounded by water and is formed by "
                "connecting adjacent lands horizontally or vertically. You may assume all "
                "four edges of the grid are all surrounded by water.</p>",
   "examples": [
     {"input": 'grid = [["1","1","1","1","0"],["1","1","0","1","0"],["1","1","0","0","0"],'
               '["0","0","0","0","0"]]', "output": "1", "explain": None},
     {"input": 'grid = [["1","1","0","0","0"],["1","1","0","0","0"],["0","0","1","0","0"],'
               '["0","0","0","1","1"]]', "output": "3", "explain": None},
   ],
   "constraints": ["m == grid.length", "n == grid[i].length", "1 <= m, n <= 300",
                   "grid[i][j] is '0' or '1'."],
 },
 "starters": {
   "java": "class Solution {\n    public int numIslands(char[][] grid) {\n        \n    }\n}",
   "python": "class Solution:\n    def numIslands(self, grid: List[List[str]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "numIslands", "args": ["grid"],
           "arg_types": {"grid": "char[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}},
 "tests": grid_tests([
     (ISL_EX1, True), (ISL_EX2, True),
     (cgrid(["1"]), False), (cgrid(["0"]), False),
     (cgrid(["10", "01"]), False),
     (cgrid(["101", "010", "101"]), False),
     (cgrid(["11111", "10001", "10101", "10001", "11111"]), False),
     (cgrid(["1011011101" * 30]), False),
     ([[x] for x in "1101" * 75], False),
     *[(rgrid(rng.randint(1, 12), rng.randint(1, 12), p, "1", "0"), False)
       for p in (0.2, 0.4, 0.5, 0.6, 0.8, 1.0)],
     (ISL_ALL, False), (ISL_CHECK, False), (ISL_RAND, False), (ISL_SNAKE, False),
 ], num_islands, "grid"),
 "hints": [
   "Scan every cell. The first time you meet a '1' you have found a new island — but "
   "only if you make sure you never count the rest of that island again.",
   "When you find a new island, flood it: visit every '1' reachable through up, down, "
   "left and right, and mark each one as seen (overwriting it with '0' is enough). "
   "Diagonal neighbours are not connected.",
   "count = 0; for each cell: if grid[r][c] == '1' then count++ and sink(r, c), where "
   "sink sets the cell to '0' and recurses (or uses a queue) into its four neighbours "
   "that are '1'. Every cell is sunk at most once, so the scan is O(m · n).",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n) for the recursion or queue"},
 "viz": "graph-bfs", "viz_input": {"mode": "islands", "grid": ISL_EX2},
 "reference": {
   "java": """class Solution {
    public int numIslands(char[][] grid) {
        int count = 0;
        for (int r = 0; r < grid.length; r++)
            for (int c = 0; c < grid[0].length; c++)
                if (grid[r][c] == '1') {
                    count++;
                    sink(grid, r, c);
                }
        return count;
    }

    private void sink(char[][] g, int r, int c) {
        if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != '1') return;
        g[r][c] = '0';
        sink(g, r + 1, c);
        sink(g, r - 1, c);
        sink(g, r, c + 1);
        sink(g, r, c - 1);
    }
}""",
   "python": """class Solution:
    def numIslands(self, grid):
        R, C = len(grid), len(grid[0])

        def sink(r, c):
            if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != "1":
                return
            grid[r][c] = "0"
            sink(r + 1, c)
            sink(r - 1, c)
            sink(r, c + 1)
            sink(r, c - 1)

        count = 0
        for r in range(R):
            for c in range(C):
                if grid[r][c] == "1":
                    count += 1
                    sink(r, c)
        return count""",
 },
 "wrong": {
   "note": "Floods all eight neighbours, so two islands touching only at a corner are "
           "counted as one.",
   "java": """class Solution {
    public int numIslands(char[][] grid) {
        int count = 0;
        for (int r = 0; r < grid.length; r++)
            for (int c = 0; c < grid[0].length; c++)
                if (grid[r][c] == '1') {
                    count++;
                    sink(grid, r, c);
                }
        return count;
    }

    private void sink(char[][] g, int r, int c) {
        if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != '1') return;
        g[r][c] = '0';
        for (int dr = -1; dr <= 1; dr++)
            for (int dc = -1; dc <= 1; dc++)
                if (dr != 0 || dc != 0) sink(g, r + dr, c + dc);
    }
}""",
 },
}

M_AREA = {
 "id": "max-area-of-island",
 "limits": {"grid.length": [1, 50], "grid[i]": [0, 1]},
 "story": {
   "title": "The Widest Scar",
   "brief": "<p>Forty-one wakes, and they are not all alike. A scout leaves a hairline "
            "scar; something heavy tears a wide one. The width of a wake is the only "
            "measure of mass the chart gives you.</p>"
            "<p>The sector grid is now numeric: <code>1</code> scarred, <code>0</code> "
            "clean. The area of a wake is the number of scarred sectors joined to it along "
            "edges. Find the widest one. If the chart is clean, the answer is 0.</p>",
   "directive": "Return the area of the largest island of 1s.",
   "reward": "The widest scar is not a ship's. It is too wide and too even — dozens of "
             "wakes laid side by side, moving in formation. A fleet. It passed close to a "
             "star that the chart marks with a single glyph the linguists translate as "
             "'cleaned'."
 },
 "spec": {
   "statement": "<p>You are given an <code>m x n</code> binary matrix <code>grid</code>. "
                "An island is a group of <code>1</code>'s (representing land) connected "
                "<strong>4-directionally</strong> (horizontal or vertical). You may assume "
                "all four edges of the grid are surrounded by water.</p>"
                "<p>The <strong>area</strong> of an island is the number of cells with a "
                "value <code>1</code> in the island.</p>"
                "<p>Return <em>the maximum <strong>area</strong> of an island in</em> "
                "<code>grid</code>. If there is no island, return <code>0</code>.</p>",
   "examples": [
     {"input": "grid = " + str(AREA_EX1).replace(" ", ""), "output": "6",
      "explain": "The answer is not 11, because the island must be connected "
                 "4-directionally."},
     {"input": "grid = [[0,0,0,0,0,0,0,0]]", "output": "0", "explain": None},
   ],
   "constraints": ["m == grid.length", "n == grid[i].length", "1 <= m, n <= 50",
                   "grid[i][j] is either 0 or 1."],
 },
 "starters": {
   "java": "class Solution {\n    public int maxAreaOfIsland(int[][] grid) {\n        \n    }\n}",
   "python": "class Solution:\n    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "maxAreaOfIsland", "args": ["grid"],
           "arg_types": {"grid": "int[][]"}, "compare": "exact"},
 "tests": grid_tests([
     (AREA_EX1, True), ([[0] * 8], True),
     ([[1]], False), ([[0]], False),
     ([[1, 0, 1], [1, 0, 1], [1, 1, 1]], False),
     ([[0, 1, 1], [1, 1, 0], [0, 1, 0]], False),
     ([[1, 1, 1], [0, 0, 1], [1, 1, 1], [1, 0, 0], [1, 1, 1]], False),
     ([[1, 0], [0, 1]], False),
     *[(rgrid(rng.randint(1, 15), rng.randint(1, 15), p, 1, 0), False)
       for p in (0.3, 0.45, 0.55, 0.65, 0.8)],
     ([[1] * 50 for _ in range(50)], False),
     (checker(50, 50, 1, 0), False),
     (snake(50, 50, 1, 0), False),
     ([[1 if c == 0 or r == 49 or (c % 2 == 0 and r % 4 != 0) or (c % 4 == 1 and r == 0)
        or (c % 4 == 3 and r == 0) else 0 for c in range(50)] for r in range(50)], False),
     (rgrid(50, 50, 0.6, 1, 0), False),
 ], max_area, "grid"),
 "hints": [
   "This is Number of Islands, but instead of counting islands you measure each one as "
   "you flood it, and keep the largest.",
   "Write the flood so it <em>returns</em> the number of cells it visited: 0 for water, "
   "an already-visited cell or out of bounds; otherwise 1 plus the floods of its four "
   "neighbours. Mark the cell visited before you recurse.",
   "best = max(best, area(r, c)) for every cell. Each cell is visited once in total, so "
   "O(m · n). Exploring only right and down is a classic mistake: a U-shaped island "
   "would be split into pieces.",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n)"},
 "viz": "graph-bfs", "viz_input": {"mode": "area", "grid": [[0, 0, 1, 0, 0, 0, 0, 1, 0],
                                                         [0, 0, 1, 0, 0, 0, 0, 1, 1],
                                                         [1, 1, 1, 0, 1, 0, 0, 0, 0],
                                                         [0, 0, 0, 0, 1, 1, 0, 0, 1],
                                                         [0, 0, 0, 0, 1, 1, 0, 1, 1]]},
 "reference": {
   "java": """class Solution {
    public int maxAreaOfIsland(int[][] grid) {
        int best = 0;
        for (int r = 0; r < grid.length; r++)
            for (int c = 0; c < grid[0].length; c++)
                best = Math.max(best, area(grid, r, c));
        return best;
    }

    private int area(int[][] g, int r, int c) {
        if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != 1) return 0;
        g[r][c] = 0;
        return 1 + area(g, r + 1, c) + area(g, r - 1, c) + area(g, r, c + 1) + area(g, r, c - 1);
    }
}""",
   "python": """class Solution:
    def maxAreaOfIsland(self, grid):
        R, C = len(grid), len(grid[0])

        def area(r, c):
            if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != 1:
                return 0
            grid[r][c] = 0
            return 1 + area(r + 1, c) + area(r - 1, c) + area(r, c + 1) + area(r, c - 1)

        return max(area(r, c) for r in range(R) for c in range(C))""",
 },
 "wrong": {
   "note": "Floods only right and down (\"the scan already covered up and left\"), so a "
           "U-shaped island is measured as separate pieces.",
   "java": """class Solution {
    public int maxAreaOfIsland(int[][] grid) {
        int best = 0;
        for (int r = 0; r < grid.length; r++)
            for (int c = 0; c < grid[0].length; c++)
                best = Math.max(best, area(grid, r, c));
        return best;
    }

    private int area(int[][] g, int r, int c) {
        if (r >= g.length || c >= g[0].length || g[r][c] != 1) return 0;
        g[r][c] = 0;
        return 1 + area(g, r + 1, c) + area(g, r, c + 1);
    }
}""",
 },
}

M_CLONE = {
 "id": "clone-graph",
 "limits": {"node.length": [0, 100], "node[i]": [1, 100]},
 "story": {
   "title": "A Copy for the Fleet",
   "brief": "<p>The chart is also a network: stars are nodes, and every wake joins the two "
            "stars it runs between. The archive holds the only copy, and the archive is "
            "watched — anything written into it is read by the sophons before the ink "
            "dries.</p>"
            "<p>The fleet's navigators need their own copy to annotate in private. You are "
            "handed one star of the archive network. Build a complete duplicate: a new "
            "node for every star, joined exactly as the originals are. Not one pointer in "
            "the copy may lead back into the archive. Each star's <code>val</code> is its "
            "catalogue number, and the copy keeps the numbering.</p>",
   "directive": "Return a deep copy of the connected undirected graph.",
   "reward": "The navigators' copy is clean: not one reference reaches back into the "
             "archive. They start drawing on it at once, and the first thing they mark is "
             "how many wakes pass through the stars nearest the Sun."
 },
 "spec": {
   "statement": "<p>Given a reference of a node in a <strong>connected</strong> undirected "
                "graph, return a <strong>deep copy</strong> (clone) of the graph.</p>"
                "<p>Each node in the graph contains a value (<code>int</code>) and a list "
                "(<code>List[Node]</code>) of its neighbors.</p>"
                "<pre>class Node {\n    public int val;\n    public List&lt;Node&gt; neighbors;\n}</pre>"
                "<p><strong>Test case format:</strong> for simplicity, each node's value is "
                "the same as the node's index (1-indexed). For example, the first node "
                "with <code>val == 1</code>, the second node with <code>val == 2</code>, "
                "and so on. The graph is represented in the test case using an adjacency "
                "list: each list describes the set of neighbors of a node in the graph.</p>"
                "<p>The given node will always be the first node with <code>val = 1</code>. "
                "You must return the <strong>copy of the given node</strong> as a reference "
                "to the cloned graph.</p>"
                "<p><em>Judge note: after your method returns, every original node is "
                "renumbered. A clone that still points at any original node then prints "
                "the wrong values.</em></p>",
   "examples": [
     {"input": "adjList = [[2,4],[1,3],[2,4],[1,3]]", "output": "[[2,4],[1,3],[2,4],[1,3]]",
      "explain": "There are 4 nodes in the graph. Node 1's neighbors are nodes 2 and 4; "
                 "node 2's are 1 and 3; node 3's are 2 and 4; node 4's are 1 and 3."},
     {"input": "adjList = [[]]", "output": "[[]]",
      "explain": "The graph is one node with no neighbors."},
     {"input": "adjList = []", "output": "[]", "explain": "An empty graph: no nodes."},
   ],
   "constraints": ["The number of nodes in the graph is in the range [0, 100].",
                   "1 <= Node.val <= 100", "Node.val is unique for each node.",
                   "There are no repeated edges and no self-loops in the graph.",
                   "The graph is connected and all nodes can be visited starting from the "
                   "given node."],
 },
 "starters": {
   "java": "/*\n// Definition for a Node.\nclass Node {\n    public int val;\n    public List<Node> neighbors;\n"
           "    public Node() {\n        val = 0;\n        neighbors = new ArrayList<Node>();\n    }\n"
           "    public Node(int _val) {\n        val = _val;\n        neighbors = new ArrayList<Node>();\n    }\n"
           "    public Node(int _val, ArrayList<Node> _neighbors) {\n        val = _val;\n        neighbors = _neighbors;\n    }\n}\n*/\n\n"
           "import java.util.*;\n\nclass Solution {\n    public Node cloneGraph(Node node) {\n        \n    }\n}",
   "python": "\"\"\"\n# Definition for a Node.\nclass Node:\n    def __init__(self, val = 0, neighbors = None):\n"
             "        self.val = val\n        self.neighbors = neighbors if neighbors is not None else []\n\"\"\"\n\n"
             "from typing import Optional\n\nclass Solution:\n    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:\n        pass",
 },
 "judge": {"kind": "function", "entry": "cloneGraph", "args": ["node"],
           "arg_types": {"node": "graph"}, "ret": "graph", "node_class": "graph",
           "alias_probe": "graph", "compare": "exact"},
 "tests": [t({"node": adj}, [sorted(r) for r in adj], vis) for adj, vis in [
     (CLONE_EX1, True), ([[]], True), ([], True),
     ([[2], [1]], False),
     ([[2], [1, 3], [2, 4], [3, 5], [4]], False),
     ([[2, 3, 4, 5, 6], [1], [1], [1], [1], [1]], False),
     ([[3, 2], [1, 3], [2, 1]], False),
     (connected_graph(10, 0), False),
     (connected_graph(12, 20), False),
     (connected_graph(50, 0), False),
     (connected_graph(100, 300), False),
     (connected_graph(100, 1500), False),
     (complete_graph(100), False),
 ]],
 "hints": [
   "Walk the graph from the given node (DFS or BFS). The difficulty is not the walk: "
   "it is that the graph has cycles, so you will reach the same original node many times "
   "and must hand back the <em>same</em> copy every time.",
   "Keep a map from original node to its copy. When you meet a node: if it is in the map, "
   "use the existing copy; otherwise create the copy, put it in the map <em>before</em> "
   "visiting its neighbours (that is what stops the cycle), then fill in its neighbours.",
   "clone(n): if n in copies return copies[n]; c = new Node(n.val); copies[n] = c; for nb "
   "in n.neighbors: c.neighbors.add(clone(nb)); return c. Each node and edge is handled "
   "once: O(V + E). Adding <code>nb</code> instead of <code>clone(nb)</code> leaves the "
   "copy pointing back into the original.",
 ],
 "complexity": {"time": "O(V + E)", "space": "O(V)"},
 "viz": "graph-bfs", "viz_input": {"mode": "clone", "adj": CLONE_EX1},
 "reference": {
   "java": """import java.util.*;

class Solution {
    private final Map<Node, Node> copies = new HashMap<>();

    public Node cloneGraph(Node node) {
        if (node == null) return null;
        Node seen = copies.get(node);
        if (seen != null) return seen;
        Node copy = new Node(node.val);
        copies.put(node, copy);
        for (Node nb : node.neighbors) copy.neighbors.add(cloneGraph(nb));
        return copy;
    }
}""",
   "python": """class Solution:
    def cloneGraph(self, node):
        copies = {}

        def clone(n):
            if n in copies:
                return copies[n]
            c = Node(n.val)
            copies[n] = c
            for nb in n.neighbors:
                c.neighbors.append(clone(nb))
            return c

        return clone(node) if node else None""",
 },
 "wrong": {
   "note": "Creates a copy of every node but fills each copy's neighbour list with the "
           "ORIGINAL neighbours, so the clone leads straight back into the input graph.",
   "java": """import java.util.*;

class Solution {
    public Node cloneGraph(Node node) {
        if (node == null) return null;
        Map<Node, Node> copies = new HashMap<>();
        Deque<Node> q = new ArrayDeque<>();
        copies.put(node, new Node(node.val));
        q.add(node);
        while (!q.isEmpty()) {
            Node cur = q.poll();
            for (Node nb : cur.neighbors) {
                if (!copies.containsKey(nb)) {
                    copies.put(nb, new Node(nb.val));
                    q.add(nb);
                }
                copies.get(cur).neighbors.add(nb);
            }
        }
        return copies.get(node);
    }
}""",
 },
}

M_WALLS = {
 "id": "walls-and-gates",
 "limits": {"rooms.length": [1, 250], "rooms[i]": [-1, INF]},
 "story": {
   "title": "Distance to Shelter",
   "brief": "<p>If a fleet that 'cleans' stars has passed this way before, the outer "
            "colonies need to know how far each of them is from cover. Mapping lays the "
            "sectors out again: <code>-1</code> is a debris field no ship can cross, "
            "<code>0</code> is a shelter — a gravitational shadow behind a gas giant — and "
            "<code>2147483647</code> is open space.</p>"
            "<p>Overwrite every open sector with the number of jumps (up, down, left, "
            "right) to its nearest shelter. A sector that cannot reach any shelter keeps "
            "its value. There are many shelters, and every sector needs the "
            "<em>nearest</em> one.</p>",
   "directive": "Fill each empty room with the distance to its nearest gate, in place.",
   "reward": "Most colonies are within four jumps of cover. Eleven are not, and two can "
             "reach no shelter at all. Their names go on a list that is not made public."
 },
 "spec": {
   "statement": "<p>You are given an <code>m x n</code> grid <code>rooms</code> "
                "initialized with these three possible values:</p>"
                "<ul><li><code>-1</code> — a wall or an obstacle.</li>"
                "<li><code>0</code> — a gate.</li>"
                "<li><code>INF</code> — infinity, an empty room. We use the value "
                "<code>2<sup>31</sup> - 1 = 2147483647</code> to represent <code>INF</code> "
                "as you may assume that the distance to a gate is less than "
                "<code>2147483647</code>.</li></ul>"
                "<p>Fill each empty room with the distance to <em>its nearest gate</em>. If "
                "it is impossible to reach a gate, it should be filled with "
                "<code>INF</code>.</p>"
                "<p>Modify <code>rooms</code> in place; do not return anything.</p>",
   "examples": [
     {"input": "rooms = [[2147483647,-1,0,2147483647],[2147483647,2147483647,2147483647,-1],"
               "[2147483647,-1,2147483647,-1],[0,-1,2147483647,2147483647]]",
      "output": "[[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]]", "explain": None},
     {"input": "rooms = [[-1]]", "output": "[[-1]]", "explain": None},
   ],
   "constraints": ["m == rooms.length", "n == rooms[i].length", "1 <= m, n <= 250",
                   "rooms[i][j] is -1, 0, or 2^31 - 1."],
 },
 "starters": {
   "java": "class Solution {\n    public void wallsAndGates(int[][] rooms) {\n        \n    }\n}",
   "python": "class Solution:\n    def wallsAndGates(self, rooms: List[List[int]]) -> None:\n"
             "        \"\"\"\n        Do not return anything, modify rooms in-place instead.\n        \"\"\"\n        pass",
 },
 "judge": {"kind": "inplace", "entry": "wallsAndGates", "args": ["rooms"], "inplace_arg": 0,
           "arg_types": {"rooms": "int[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 200, "python": 3000}},
 "tests": grid_tests([
     (WG_EX1, True), ([[-1]], True),
     ([[INF]], False), ([[0]], False),
     ([[0, INF, INF, INF, 0]], False),
     ([[INF, INF, INF], [INF, -1, -1], [INF, -1, INF], [0, -1, INF]], False),
     ([[INF, -1, 0], [-1, INF, INF], [0, INF, INF]], False),
     *[(wg_random(rng.randint(1, 12), rng.randint(1, 12), gp, wp), False)
       for gp, wp in ((0.05, 0.2), (0.1, 0.3), (0.2, 0.1), (0.02, 0.4), (0.0, 0.2))],
     ([[INF] * 60 for _ in range(60)], False),
     (WG_SNAKE, False),
     (WG_CORNER, False),
     (WG_FOUR, False),
 ], walls_gates, "rooms"),
 "hints": [
   "Searching outward from every empty room finds the right answer, but repeats almost "
   "all of the work: a 250 x 250 grid has 62,500 rooms, and each search can cover most "
   "of the grid.",
   "Turn it around. Start one breadth-first search from <em>all gates at once</em>: put "
   "every gate in the queue at distance 0. BFS reaches cells in order of distance, so the "
   "first gate to reach a room is its nearest one. (A DFS from each gate that overwrites "
   "any larger distance is correct too, but on an open grid it keeps re-walking rooms "
   "with ever-smaller distances and times out.)",
   "Queue every cell with value 0. Pop (r, c); for each neighbour holding INF, set it to "
   "rooms[r][c] + 1 and push it. Walls (-1), gates and already-filled rooms are never "
   "pushed again, so every cell is processed once: O(m · n).",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n)"},
 "viz": "graph-bfs", "viz_input": {"mode": "gates", "grid": WG_EX1},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public void wallsAndGates(int[][] rooms) {
        int R = rooms.length, C = rooms[0].length;
        int[] q = new int[R * C];
        int head = 0, tail = 0;
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (rooms[r][c] == 0) q[tail++] = r * C + c;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        while (head < tail) {
            int cur = q[head++], r = cur / C, c = cur % C;
            for (int k = 0; k < 4; k++) {
                int nr = r + dr[k], nc = c + dc[k];
                if (nr < 0 || nc < 0 || nr >= R || nc >= C || rooms[nr][nc] != Integer.MAX_VALUE) continue;
                rooms[nr][nc] = rooms[r][c] + 1;
                q[tail++] = nr * C + nc;
            }
        }
    }
}""",
   "python": """from collections import deque


class Solution:
    def wallsAndGates(self, rooms):
        INF = 2147483647
        R, C = len(rooms), len(rooms[0])
        q = deque((r, c) for r in range(R) for c in range(C) if rooms[r][c] == 0)
        while q:
            r, c = q.popleft()
            d = rooms[r][c] + 1
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < R and 0 <= nc < C and rooms[nr][nc] == INF:
                    rooms[nr][nc] = d
                    q.append((nr, nc))""",
 },
 "wrong": {
   "note": "Runs a BFS from one gate at a time and only fills rooms that are still INF, "
           "so the first gate scanned claims every room it can reach, near or far.",
   "java": """import java.util.*;

class Solution {
    public void wallsAndGates(int[][] rooms) {
        int R = rooms.length, C = rooms[0].length;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (rooms[r][c] != 0) continue;
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c});
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || rooms[nr][nc] != Integer.MAX_VALUE) continue;
                        rooms[nr][nc] = rooms[cur[0]][cur[1]] + 1;
                        q.add(new int[]{nr, nc});
                    }
                }
            }
    }
}""",
 },
 "slow": {
   "note": "Correct, but runs a separate BFS from every empty room to find its nearest "
           "gate — O((m · n)^2) when gates are few and far.",
   "java": """import java.util.*;

class Solution {
    public void wallsAndGates(int[][] rooms) {
        int R = rooms.length, C = rooms[0].length;
        int[][] out = new int[R][];
        for (int r = 0; r < R; r++) out[r] = rooms[r].clone();
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (rooms[r][c] != Integer.MAX_VALUE) continue;
                boolean[][] seen = new boolean[R][C];
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c, 0});
                seen[r][c] = true;
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    if (rooms[cur[0]][cur[1]] == 0) { out[r][c] = cur[2]; break; }
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || seen[nr][nc] || rooms[nr][nc] == -1) continue;
                        seen[nr][nc] = true;
                        q.add(new int[]{nr, nc, cur[2] + 1});
                    }
                }
            }
        for (int r = 0; r < R; r++) rooms[r] = out[r];
    }
}""",
 },
}

PA_EX1 = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]
PA_SPIRAL = [[0] * 200 for _ in range(200)]
for _i, (_r, _c) in enumerate(spiral_cells(200, 200)):
    PA_SPIRAL[_r][_c] = _i
SR_EX1 = cgrid(["XXXX", "XOOX", "XXOX", "XOXX"])
SR_RING = [["X"] * 200] + [["X"] + ["O"] * 198 + ["X"] for _ in range(198)] + [["X"] * 200]


def oranges_snake():
    g = snake(10, 10, 1, 0)
    g[0][0] = 2
    return g


M_ORANGES = {
 "id": "rotting-oranges",
 "limits": {"grid.length": [1, 10], "grid[i]": [0, 2]},
 "story": {
   "title": "Sophon Contagion",
   "brief": "<p>The colonies talk to each other through a lattice of relay stations, and "
            "the lattice has been compromised. A sophon-turned relay corrupts every clean "
            "relay it shares an edge with, one minute per hop.</p>"
            "<p>In the grid, <code>2</code> is a compromised relay, <code>1</code> a clean "
            "one and <code>0</code> an empty sector. How many minutes until no clean relay "
            "is left? If some clean relay can never be reached, the contagion never "
            "finishes: answer <code>-1</code> — and those are the relays to keep.</p>",
   "directive": "Return the minutes until no fresh orange remains, or -1.",
   "reward": "Four minutes for the inner lattice. But three relays on the rim sit behind "
             "empty sectors where no corruption can cross — and Mapping moves every "
             "conversation that matters onto them."
 },
 "spec": {
   "statement": "<p>You are given an <code>m x n</code> <code>grid</code> where each cell "
                "can have one of three values:</p>"
                "<ul><li><code>0</code> representing an empty cell,</li>"
                "<li><code>1</code> representing a fresh orange, or</li>"
                "<li><code>2</code> representing a rotten orange.</li></ul>"
                "<p>Every minute, any fresh orange that is <strong>4-directionally "
                "adjacent</strong> to a rotten orange becomes rotten.</p>"
                "<p>Return <em>the minimum number of minutes that must elapse until no "
                "cell has a fresh orange</em>. If <em>this is impossible, return</em> "
                "<code>-1</code>.</p>",
   "examples": [
     {"input": "grid = [[2,1,1],[1,1,0],[0,1,1]]", "output": "4", "explain": None},
     {"input": "grid = [[2,1,1],[0,1,1],[1,0,1]]", "output": "-1",
      "explain": "The orange in the bottom left corner (row 2, column 0) is never rotten, "
                 "because rotting only happens 4-directionally."},
     {"input": "grid = [[0,2]]", "output": "0",
      "explain": "Since there are already no fresh oranges at minute 0, the answer is just 0."},
   ],
   "constraints": ["m == grid.length", "n == grid[i].length", "1 <= m, n <= 10",
                   "grid[i][j] is 0, 1, or 2."],
 },
 "starters": {
   "java": "class Solution {\n    public int orangesRotting(int[][] grid) {\n        \n    }\n}",
   "python": "class Solution:\n    def orangesRotting(self, grid: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "orangesRotting", "args": ["grid"],
           "arg_types": {"grid": "int[][]"}, "compare": "exact"},
 "tests": grid_tests([
     ([[2, 1, 1], [1, 1, 0], [0, 1, 1]], True),
     ([[2, 1, 1], [0, 1, 1], [1, 0, 1]], True),
     ([[0, 2]], True),
     ([[0]], False), ([[1]], False), ([[2]], False),
     ([[2, 2], [1, 1]], False),
     ([[1, 2, 1, 1, 1, 1, 1, 1, 1, 2]], False),
     ([[2], [1], [1], [0], [1]], False),
     ([[2, 1, 1], [1, 1, 1], [1, 1, 2]], False),
     (oranges_snake(), False),
     ([[1] * 10 for _ in range(9)] + [[1] * 9 + [2]], False),
     *[([[rng.choice(w) for _ in range(C)] for _ in range(R)], False)
       for R, C, w in ((10, 10, [1, 1, 1, 2]), (10, 10, [0, 1, 1, 1, 1, 1, 2]),
                       (7, 9, [0, 1, 2]), (10, 10, [1] * 30 + [2]), (5, 10, [0, 0, 1, 1, 2]),
                       (10, 3, [1, 1, 0]), (8, 8, [1, 1, 1, 1, 0, 2]), (10, 10, [0, 1]))],
 ], oranges, "grid"),
 "hints": [
   "Rot spreads from every rotten orange at the same time, one ring per minute. That is "
   "a breadth-first search with several starting points.",
   "Put every rotten orange in the queue first and count the fresh ones. Then process the "
   "queue <em>one level at a time</em> (all cells currently in it = one minute), rotting "
   "fresh neighbours and pushing them.",
   "Loop while the queue is non-empty AND fresh > 0: process q.size() cells, then "
   "minutes++. Stopping when fresh hits 0 avoids counting a final minute in which nothing "
   "rots. Return fresh == 0 ? minutes : -1. O(m · n).",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n)"},
 "viz": "graph-bfs", "viz_input": {"mode": "rot", "grid": [[2, 1, 1], [1, 1, 0], [0, 1, 1]]},
 "reference": {
   "java": """class Solution {
    public int orangesRotting(int[][] grid) {
        int R = grid.length, C = grid[0].length, fresh = 0;
        int[] q = new int[R * C];
        int head = 0, tail = 0;
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (grid[r][c] == 2) q[tail++] = r * C + c;
                else if (grid[r][c] == 1) fresh++;
            }
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        int minutes = 0;
        while (head < tail && fresh > 0) {
            int end = tail;
            while (head < end) {
                int cur = q[head++], r = cur / C, c = cur % C;
                for (int k = 0; k < 4; k++) {
                    int nr = r + dr[k], nc = c + dc[k];
                    if (nr < 0 || nc < 0 || nr >= R || nc >= C || grid[nr][nc] != 1) continue;
                    grid[nr][nc] = 2;
                    fresh--;
                    q[tail++] = nr * C + nc;
                }
            }
            minutes++;
        }
        return fresh == 0 ? minutes : -1;
    }
}""",
   "python": """from collections import deque


class Solution:
    def orangesRotting(self, grid):
        R, C = len(grid), len(grid[0])
        q = deque((r, c) for r in range(R) for c in range(C) if grid[r][c] == 2)
        fresh = sum(row.count(1) for row in grid)
        minutes = 0
        while q and fresh:
            for _ in range(len(q)):
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        q.append((nr, nc))
            minutes += 1
        return -1 if fresh else minutes""",
 },
 "wrong": {
   "note": "Keeps going until the queue is empty, so the last round — the one in which "
           "nothing new rots — is counted as an extra minute.",
   "java": """import java.util.*;

class Solution {
    public int orangesRotting(int[][] grid) {
        int R = grid.length, C = grid[0].length, fresh = 0;
        Deque<int[]> q = new ArrayDeque<>();
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (grid[r][c] == 2) q.add(new int[]{r, c});
                else if (grid[r][c] == 1) fresh++;
            }
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        int minutes = 0;
        while (!q.isEmpty()) {
            for (int s = q.size(); s > 0; s--) {
                int[] cur = q.poll();
                for (int k = 0; k < 4; k++) {
                    int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                    if (nr < 0 || nc < 0 || nr >= R || nc >= C || grid[nr][nc] != 1) continue;
                    grid[nr][nc] = 2;
                    fresh--;
                    q.add(new int[]{nr, nc});
                }
            }
            minutes++;
        }
        return fresh == 0 ? minutes : -1;
    }
}""",
 },
}

M_PACIFIC = {
 "id": "pacific-atlantic-water-flow",
 "limits": {"heights.length": [1, 200], "heights[i]": [0, 100000]},
 "story": {
   "title": "Two Shores",
   "brief": "<p>The listening posts sit on two edges of the mapped region: the "
            "<strong>Sunward</strong> post hears everything that drifts off the top or "
            "left edge, the <strong>Darkward</strong> post everything that drifts off the "
            "bottom or right edge.</p>"
            "<p>Mapping has a potential map: each sector's value is its gravitational "
            "height. A drifting beacon moves to any edge-adjacent sector whose height is "
            "<em>equal or lower</em>, and drifts off the map from any sector on an edge. A "
            "beacon is only worth placing where it can reach <em>both</em> posts. Find "
            "every such sector.</p>",
   "directive": "Return every cell from which water can reach both the Pacific and the "
                "Atlantic.",
   "reward": "Seven sectors in the test patch, a few hundred across the whole region. The "
             "beacons go out quietly, hidden in debris, and both posts start hearing them "
             "within a week."
 },
 "spec": {
   "statement": "<p>There is an <code>m x n</code> rectangular island that borders both "
                "the <strong>Pacific Ocean</strong> and <strong>Atlantic Ocean</strong>. The "
                "Pacific Ocean touches the island's left and top edges, and the Atlantic "
                "Ocean touches the island's right and bottom edges.</p>"
                "<p>The island is partitioned into a grid of square cells. You are given an "
                "<code>m x n</code> integer matrix <code>heights</code> where "
                "<code>heights[r][c]</code> represents the height above sea level of the "
                "cell at coordinate <code>(r, c)</code>.</p>"
                "<p>The island receives a lot of rain, and the rain water can flow to "
                "neighboring cells directly north, south, east, and west if the "
                "neighboring cell's height is <strong>less than or equal to</strong> the "
                "current cell's height. Water can flow from any cell adjacent to an ocean "
                "into the ocean.</p>"
                "<p>Return <em>a <strong>2D list</strong> of grid coordinates</em> "
                "<code>result</code> <em>where</em> <code>result[i] = [r<sub>i</sub>, "
                "c<sub>i</sub>]</code> <em>denotes that rain water can flow from cell</em> "
                "<code>(r<sub>i</sub>, c<sub>i</sub>)</code> <em>to <strong>both</strong> "
                "the Pacific and Atlantic oceans</em>. Any order is accepted.</p>",
   "examples": [
     {"input": "heights = [[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]",
      "output": "[[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]",
      "explain": "For example, from [2,2] water can flow to the Pacific via [1,2] -> [0,2] "
                 "and to the Atlantic via [2,3] -> [2,4] (or [3,2] -> [4,2])."},
     {"input": "heights = [[1]]", "output": "[[0,0]]",
      "explain": "The water can flow from the only cell to both oceans."},
   ],
   "constraints": ["m == heights.length", "n == heights[r].length", "1 <= m, n <= 200",
                   "0 <= heights[r][c] <= 10^5"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<List<Integer>> pacificAtlantic(int[][] heights) {\n        \n    }\n}",
   "python": "class Solution:\n    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "pacificAtlantic", "args": ["heights"],
           "arg_types": {"heights": "int[][]"}, "compare": "unordered",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 3000}},
 "tests": grid_tests([
     (PA_EX1, True), ([[1]], True),
     ([[1, 2], [4, 3]], False),
     ([[3, 3, 3], [3, 1, 3], [0, 2, 4]], False),
     ([[10, 10, 10], [10, 1, 10], [10, 10, 10]], False),
     ([[1, 2, 3, 4, 5]], False), ([[5], [4], [3], [2], [1]], False),
     *[([[rng.randint(0, hi) for _ in range(C)] for _ in range(R)], False)
       for R, C, hi in ((6, 7, 3), (10, 10, 2), (12, 9, 10), (14, 14, 100000), (8, 13, 1),
                        (1, 30, 4), (30, 1, 4))],
     ([[rng.randint(0, 100000) for _ in range(200)] for _ in range(200)], False),
     ([[rng.randint(0, 2) for _ in range(200)] for _ in range(200)], False),
     ([[7] * 200 for _ in range(200)], False),
     (PA_SPIRAL, False),
 ], pacific_atlantic, "heights"),
 "hints": [
   "Asking every cell \"can water from here reach both oceans?\" means one search per "
   "cell — on a flat 200 x 200 island, 40,000 searches of 40,000 cells each.",
   "Reverse the flow. Start at the ocean and climb: from the Pacific edge cells, walk to "
   "neighbours that are <em>equal or higher</em>. Every cell you reach can drain into "
   "the Pacific. Do the same from the Atlantic edges.",
   "Two floods (BFS or DFS), each marking a boolean grid: pac from row 0 and column 0, atl "
   "from row m-1 and column n-1, stepping to a neighbour when heights[nb] >= heights[cur]. "
   "The answer is every cell marked in both. Each flood visits each cell once: O(m · n).",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n)"},
 "viz": "graph-bfs", "viz_input": {"mode": "oceans", "grid": PA_EX1},
 "reference": {
   "java": """import java.util.*;

class Solution {
    private int R, C;
    private int[][] h;

    public List<List<Integer>> pacificAtlantic(int[][] heights) {
        h = heights;
        R = h.length;
        C = h[0].length;
        boolean[][] pac = new boolean[R][C], atl = new boolean[R][C];
        for (int c = 0; c < C; c++) {
            climb(pac, 0, c, -1);
            climb(atl, R - 1, c, -1);
        }
        for (int r = 0; r < R; r++) {
            climb(pac, r, 0, -1);
            climb(atl, r, C - 1, -1);
        }
        List<List<Integer>> out = new ArrayList<>();
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (pac[r][c] && atl[r][c]) out.add(Arrays.asList(r, c));
        return out;
    }

    private void climb(boolean[][] seen, int r, int c, int from) {
        if (r < 0 || c < 0 || r >= R || c >= C || seen[r][c] || h[r][c] < from) return;
        seen[r][c] = true;
        climb(seen, r + 1, c, h[r][c]);
        climb(seen, r - 1, c, h[r][c]);
        climb(seen, r, c + 1, h[r][c]);
        climb(seen, r, c - 1, h[r][c]);
    }
}""",
   "python": """class Solution:
    def pacificAtlantic(self, heights):
        R, C = len(heights), len(heights[0])
        pac, atl = set(), set()

        def climb(r, c, seen, frm):
            if r < 0 or c < 0 or r >= R or c >= C or (r, c) in seen or heights[r][c] < frm:
                return
            seen.add((r, c))
            h = heights[r][c]
            climb(r + 1, c, seen, h)
            climb(r - 1, c, seen, h)
            climb(r, c + 1, seen, h)
            climb(r, c - 1, seen, h)

        for c in range(C):
            climb(0, c, pac, -1)
            climb(R - 1, c, atl, -1)
        for r in range(R):
            climb(r, 0, pac, -1)
            climb(r, C - 1, atl, -1)
        return [[r, c] for r in range(R) for c in range(C) if (r, c) in pac and (r, c) in atl]""",
 },
 "wrong": {
   "note": "Climbs only to strictly HIGHER neighbours, forgetting that water also flows "
           "across cells of equal height — every plateau is lost.",
   "java": """import java.util.*;

class Solution {
    private int R, C;
    private int[][] h;

    public List<List<Integer>> pacificAtlantic(int[][] heights) {
        h = heights;
        R = h.length;
        C = h[0].length;
        boolean[][] pac = new boolean[R][C], atl = new boolean[R][C];
        for (int c = 0; c < C; c++) {
            climb(pac, 0, c, -1);
            climb(atl, R - 1, c, -1);
        }
        for (int r = 0; r < R; r++) {
            climb(pac, r, 0, -1);
            climb(atl, r, C - 1, -1);
        }
        List<List<Integer>> out = new ArrayList<>();
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (pac[r][c] && atl[r][c]) out.add(Arrays.asList(r, c));
        return out;
    }

    private void climb(boolean[][] seen, int r, int c, int from) {
        if (r < 0 || c < 0 || r >= R || c >= C || seen[r][c] || h[r][c] <= from) return;
        seen[r][c] = true;
        climb(seen, r + 1, c, h[r][c]);
        climb(seen, r - 1, c, h[r][c]);
        climb(seen, r, c + 1, h[r][c]);
        climb(seen, r, c - 1, h[r][c]);
    }
}""",
 },
 "slow": {
   "note": "Correct, but runs a separate downhill search from every cell to see which "
           "edges it reaches — O((m · n)^2) on a flat island.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> pacificAtlantic(int[][] h) {
        int R = h.length, C = h[0].length;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        List<List<Integer>> out = new ArrayList<>();
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                boolean[][] seen = new boolean[R][C];
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c});
                seen[r][c] = true;
                boolean pac = false, atl = false;
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    if (cur[0] == 0 || cur[1] == 0) pac = true;
                    if (cur[0] == R - 1 || cur[1] == C - 1) atl = true;
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || seen[nr][nc]) continue;
                        if (h[nr][nc] > h[cur[0]][cur[1]]) continue;
                        seen[nr][nc] = true;
                        q.add(new int[]{nr, nc});
                    }
                }
                if (pac && atl) out.add(Arrays.asList(r, c));
            }
        return out;
    }
}""",
 },
}

M_SURROUNDED = {
 "id": "surrounded-regions",
 "limits": {"board.length": [1, 200]},
 "story": {
   "title": "Black Domains",
   "brief": "<p>Where enough wakes cross, the scars close around a pocket of clean space "
            "and seal it. Inside, light slows to a crawl; nothing that enters ever "
            "signals out. The navigators call them black domains, and they want them "
            "marked as solid on the chart so no one plots a course through one.</p>"
            "<p>On the board, <code>'X'</code> is scarred space and <code>'O'</code> clean "
            "space. A region of <code>'O'</code> cells (joined along edges) is sealed if "
            "none of its cells lies on the edge of the board. Overwrite every sealed "
            "region with <code>'X'</code>, in place. Regions that reach the edge stay "
            "open.</p>",
   "directive": "Capture every region of 'O' not connected to the border.",
   "reward": "The sealed pockets go dark on the chart. One of them is not natural: its "
             "walls are too regular, too recent. Someone made it on purpose, to hide in."
 },
 "spec": {
   "statement": "<p>You are given an <code>m x n</code> matrix <code>board</code> "
                "containing letters <code>'X'</code> and <code>'O'</code>. "
                "<strong>Capture regions</strong> that are <strong>surrounded</strong>:</p>"
                "<ul><li><strong>Connect</strong>: a cell is connected to adjacent cells "
                "horizontally or vertically.</li>"
                "<li><strong>Region</strong>: to form a region connect every "
                "<code>'O'</code> cell.</li>"
                "<li><strong>Surround</strong>: the region is surrounded with "
                "<code>'X'</code> cells if you can connect the region with "
                "<code>'X'</code> cells and none of the region cells are on the edge of "
                "the board.</li></ul>"
                "<p>To capture a surrounded region, replace all <code>'O'</code>s with "
                "<code>'X'</code>s <strong>in-place</strong> within the original board. "
                "You do not need to return anything.</p>",
   "examples": [
     {"input": 'board = [["X","X","X","X"],["X","O","O","X"],["X","X","O","X"],["X","O","X","X"]]',
      "output": '[["X","X","X","X"],["X","X","X","X"],["X","X","X","X"],["X","O","X","X"]]',
      "explain": "The bottom 'O' is on the edge of the board, so its region is not "
                 "surrounded and is not captured."},
     {"input": 'board = [["X"]]', "output": '[["X"]]', "explain": None},
   ],
   "constraints": ["m == board.length", "n == board[i].length", "1 <= m, n <= 200",
                   "board[i][j] is 'X' or 'O'."],
 },
 "starters": {
   "java": "class Solution {\n    public void solve(char[][] board) {\n        \n    }\n}",
   "python": "class Solution:\n    def solve(self, board: List[List[str]]) -> None:\n"
             "        \"\"\"\n        Do not return anything, modify board in-place instead.\n        \"\"\"\n        pass",
 },
 "judge": {"kind": "inplace", "entry": "solve", "args": ["board"], "inplace_arg": 0,
           "arg_types": {"board": "char[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 3000}},
 "tests": grid_tests([
     (SR_EX1, True), (cgrid(["X"]), True),
     (cgrid(["O"]), False), (cgrid(["OO", "OO"]), False),
     (cgrid(["XXX", "XOX", "XXX"]), False),
     (cgrid(["XOXXX", "XOOOX", "XXXOX", "XOOOX", "XXXXX"]), False),
     (cgrid(["XXXXX", "XOOOX", "XOXOX", "XOOOX", "XXXXX"]), False),
     (cgrid(["OXXOX", "XOOXO", "XOXOX", "OXOOO", "XXOXO"]), False),
     *[(rgrid(R, C, p, "O", "X"), False)
       for R, C, p in ((6, 6, 0.6), (10, 8, 0.5), (12, 12, 0.7), (9, 14, 0.45), (1, 12, 0.5),
                       (15, 15, 0.65))],
     ([["O"] * 200 for _ in range(200)], False),
     (SR_RING, False),
     (rgrid(200, 200, 0.62, "O", "X"), False),
     (snake(199, 199, "O", "X"), False),
 ], surrounded, "board"),
 "hints": [
   "Deciding region by region whether it touches the edge works, but the natural way to "
   "write it — search from each 'O' — repeats the same search for every cell of a large "
   "region.",
   "Flip the question: which 'O' cells are <em>safe</em>? Exactly the ones connected to "
   "an 'O' on the border. Flood from every border 'O' and mark what you reach (e.g. with "
   "a temporary 'S').",
   "1) For each border cell holding 'O', flood it, turning 'O' into 'S'. 2) Sweep the "
   "board: remaining 'O' becomes 'X' (captured), 'S' becomes 'O' again. Each cell is "
   "touched a constant number of times: O(m · n).",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m · n) for the recursion or queue"},
 "viz": "graph-bfs", "viz_input": {"mode": "capture", "grid": cgrid(["XXXXX", "XOOXX", "XXOXO",
                                                                    "XOXXO", "XXOXX"])},
 "reference": {
   "java": """class Solution {
    public void solve(char[][] board) {
        int R = board.length, C = board[0].length;
        for (int r = 0; r < R; r++) {
            mark(board, r, 0);
            mark(board, r, C - 1);
        }
        for (int c = 0; c < C; c++) {
            mark(board, 0, c);
            mark(board, R - 1, c);
        }
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                board[r][c] = board[r][c] == 'S' ? 'O' : 'X';
    }

    private void mark(char[][] b, int r, int c) {
        if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != 'O') return;
        b[r][c] = 'S';
        mark(b, r + 1, c);
        mark(b, r - 1, c);
        mark(b, r, c + 1);
        mark(b, r, c - 1);
    }
}""",
   "python": """class Solution:
    def solve(self, board):
        R, C = len(board), len(board[0])

        def mark(r, c):
            if r < 0 or c < 0 or r >= R or c >= C or board[r][c] != "O":
                return
            board[r][c] = "S"
            mark(r + 1, c)
            mark(r - 1, c)
            mark(r, c + 1)
            mark(r, c - 1)

        for r in range(R):
            mark(r, 0)
            mark(r, C - 1)
        for c in range(C):
            mark(0, c)
            mark(R - 1, c)
        for r in range(R):
            for c in range(C):
                board[r][c] = "O" if board[r][c] == "S" else "X\"""",
 },
 "wrong": {
   "note": "Treats only the 'O' cells lying ON the border as safe and captures every "
           "other 'O' — ignoring regions that reach the border through other cells.",
   "java": """class Solution {
    public void solve(char[][] board) {
        int R = board.length, C = board[0].length;
        for (int r = 1; r < R - 1; r++)
            for (int c = 1; c < C - 1; c++)
                if (board[r][c] == 'O') board[r][c] = 'X';
    }
}""",
 },
 "slow": {
   "note": "Correct, but floods the region of every 'O' cell separately to check whether "
           "it reaches the border — O((m · n)^2) on one large sealed region.",
   "java": """import java.util.*;

class Solution {
    public void solve(char[][] board) {
        int R = board.length, C = board[0].length;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        boolean[][] capture = new boolean[R][C];
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (board[r][c] != 'O') continue;
                boolean[][] seen = new boolean[R][C];
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c});
                seen[r][c] = true;
                boolean edge = false;
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    if (cur[0] == 0 || cur[1] == 0 || cur[0] == R - 1 || cur[1] == C - 1) edge = true;
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || seen[nr][nc] || board[nr][nc] != 'O') continue;
                        seen[nr][nc] = true;
                        q.add(new int[]{nr, nc});
                    }
                }
                capture[r][c] = !edge;
            }
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (capture[r][c]) board[r][c] = 'X';
    }
}""",
 },
}


def add_back_edge(n, pre):
    """Close a long cycle: course a (deep among b's prerequisites) now requires b."""
    req = [[] for _ in range(n)]
    for a, b in pre:
        req[a].append(b)
    best = None
    for b in sorted(range(n), key=lambda x: -len(req[x]))[:20]:
        dist = {b: 0}
        q = deque([b])
        while q:
            x = q.popleft()
            for y in req[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        a = max(dist, key=lambda k: (dist[k], -k))
        if dist[a] >= 2 and (best is None or dist[a] > best[0]):
            best = (dist[a], a, b)
    _, a, b = best
    return pre + [[a, b]]


CS_LAYERED = layered(2000, 2)
CS_CHAIN = [[i, i - 1] for i in range(1, 2000)]
CS_DAG = random_dag(2000, 4999)
CS_DAG_CYCLE = add_back_edge(2000, CS_DAG)
CS2_DAG = random_dag(2000, 20000)
CS2_DAG_CYCLE = add_back_edge(2000, CS2_DAG)


def course_tests(cases, solve):
    return [t({"numCourses": n, "prerequisites": pre}, solve(n, pre), vis) for n, pre, vis in cases]


COURSE_SMALL = [
    (2, [[1, 0]], True), (2, [[1, 0], [0, 1]], True),
    (1, [], False), (3, [], False),
    (3, [[1, 0], [2, 1], [0, 2]], False),
    (4, [[1, 0], [2, 0], [3, 1], [3, 2]], False),
    (6, [[1, 0], [2, 1], [4, 3], [5, 4], [3, 5]], False),
    (5, [[1, 4], [2, 4], [3, 1], [3, 2]], False),
    (8, [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3], [5, 3], [6, 4], [6, 5], [7, 6]], False),
    *[(n, random_dag(n, m), False) for n, m in ((7, 10), (12, 30), (20, 60), (50, 200))],
    *[(n, add_back_edge(n, random_dag(n, m)), False) for n, m in ((9, 20), (30, 100))],
]


M_COURSE = {
 "id": "course-schedule",
 "limits": {"numCourses": [1, 2000], "prerequisites.length": [0, 5000],
            "prerequisites[i]": [0, 1999]},
 "story": {
   "title": "Drive Research",
   "brief": "<p>The chart proves one thing beyond argument: the wakes are made by ships that "
            "bend space instead of crossing it. The Council orders a curvature drive of "
            "its own, and the research plan arrives as a list of projects and "
            "dependencies.</p>"
            "<p>There are <code>numCourses</code> projects, numbered <code>0</code> to "
            "<code>numCourses - 1</code>. A dependency <code>[a, b]</code> means project "
            "<code>b</code> must be finished before <code>a</code> can start. Somewhere in "
            "the plan, a committee may have made two projects wait on each other — "
            "directly or through a long chain. Can every project be finished?</p>",
   "directive": "Return true if all courses can be finished.",
   "reward": "The plan is sound: no project waits on itself, however far round the chain. "
             "The first theoretical group is staffed the same afternoon."
 },
 "spec": {
   "statement": "<p>There are a total of <code>numCourses</code> courses you have to take, "
                "labeled from <code>0</code> to <code>numCourses - 1</code>. You are given "
                "an array <code>prerequisites</code> where <code>prerequisites[i] = "
                "[a<sub>i</sub>, b<sub>i</sub>]</code> indicates that you "
                "<strong>must</strong> take course <code>b<sub>i</sub></code> first if you "
                "want to take course <code>a<sub>i</sub></code>.</p>"
                "<p>For example, the pair <code>[0, 1]</code> indicates that to take course "
                "<code>0</code> you have to first take course <code>1</code>.</p>"
                "<p>Return <code>true</code> if you can finish all courses. Otherwise, "
                "return <code>false</code>.</p>",
   "examples": [
     {"input": "numCourses = 2, prerequisites = [[1,0]]", "output": "true",
      "explain": "There are a total of 2 courses to take. To take course 1 you should have "
                 "finished course 0. So it is possible."},
     {"input": "numCourses = 2, prerequisites = [[1,0],[0,1]]", "output": "false",
      "explain": "To take course 1 you should have finished course 0, and to take course 0 "
                 "you should also have finished course 1. So it is impossible."},
   ],
   "constraints": ["1 <= numCourses <= 2000", "0 <= prerequisites.length <= 5000",
                   "prerequisites[i].length == 2", "0 <= a_i, b_i < numCourses",
                   "All the pairs prerequisites[i] are unique."],
 },
 "starters": {
   "java": "class Solution {\n    public boolean canFinish(int numCourses, int[][] prerequisites) {\n        \n    }\n}",
   "python": "class Solution:\n    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "canFinish", "args": ["numCourses", "prerequisites"],
           "arg_types": {"numCourses": "int", "prerequisites": "int[][]"}, "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 3000}},
 "tests": course_tests(COURSE_SMALL + [
     (2000, CS_CHAIN, False), (2000, CS_CHAIN + [[0, 1999]], False),
     (2000, CS_DAG, False), (2000, CS_DAG_CYCLE, False),
     (2000, CS_LAYERED + [[0, 1999]], False), (2000, CS_LAYERED, False),
 ], lambda n, pre: bool(kahn(n, pre))),
 "hints": [
   "Draw the courses as a directed graph. All of them can be finished exactly when the "
   "graph has no cycle.",
   "DFS with three states per course: unvisited, <em>on the current path</em>, and "
   "<em>finished</em>. Reaching a course that is on the current path is a cycle. Reaching "
   "a finished course is fine — and you must not explore it again, or a graph with many "
   "shared prerequisites makes the search exponential.",
   "Or count in-degrees (Kahn's algorithm): queue every course with no prerequisites; pop "
   "one, 'take' it, and decrement the in-degree of the courses that needed it, queueing "
   "any that reach 0. You can finish everything iff you took numCourses courses. Either "
   "way O(V + E).",
 ],
 "complexity": {"time": "O(V + E)", "space": "O(V + E)"},
 "viz": "graph-bfs", "viz_input": {"mode": "topo", "n": 6,
                                   "pre": [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3], [5, 2]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> next = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
        int[] indeg = new int[numCourses];
        for (int[] p : prerequisites) {
            next.get(p[1]).add(p[0]);
            indeg[p[0]]++;
        }
        Deque<Integer> q = new ArrayDeque<>();
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) q.add(i);
        int taken = 0;
        while (!q.isEmpty()) {
            int c = q.poll();
            taken++;
            for (int d : next.get(c)) if (--indeg[d] == 0) q.add(d);
        }
        return taken == numCourses;
    }
}""",
   "python": """class Solution:
    def canFinish(self, numCourses, prerequisites):
        need = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            need[a].append(b)
        state = [0] * numCourses  # 0 unvisited, 1 on the current path, 2 finished

        def ok(c):
            if state[c] == 1:
                return False
            if state[c] == 2:
                return True
            state[c] = 1
            for p in need[c]:
                if not ok(p):
                    return False
            state[c] = 2
            return True

        return all(ok(c) for c in range(numCourses))""",
 },
 "wrong": {
   "note": "Uses a single visited set and calls ANY revisit a cycle, so two courses sharing "
           "a prerequisite (a diamond) are wrongly reported as impossible.",
   "java": """import java.util.*;

class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> need = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) need.add(new ArrayList<>());
        for (int[] p : prerequisites) need.get(p[0]).add(p[1]);
        boolean[] visited = new boolean[numCourses];
        for (int i = 0; i < numCourses; i++)
            if (!visited[i] && !dfs(i, need, visited)) return false;
        return true;
    }

    private boolean dfs(int c, List<List<Integer>> need, boolean[] visited) {
        if (visited[c]) return false;
        visited[c] = true;
        for (int p : need.get(c)) if (!dfs(p, need, visited)) return false;
        return true;
    }
}""",
 },
 "slow": {
   "note": "Correct cycle detection with an on-path set, but never remembers courses "
           "already proven safe, so it re-walks every path through shared prerequisites "
           "— exponential on layered plans.",
   "java": """import java.util.*;

class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> need = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) need.add(new ArrayList<>());
        for (int[] p : prerequisites) need.get(p[0]).add(p[1]);
        boolean[] onPath = new boolean[numCourses];
        for (int i = 0; i < numCourses; i++) if (!dfs(i, need, onPath)) return false;
        return true;
    }

    private boolean dfs(int c, List<List<Integer>> need, boolean[] onPath) {
        if (onPath[c]) return false;
        onPath[c] = true;
        for (int p : need.get(c)) if (!dfs(p, need, onPath)) return false;
        onPath[c] = false;
        return true;
    }
}""",
 },
}

M_COURSE2 = {
 "id": "course-schedule-ii",
 "limits": {"numCourses": [1, 2000], "prerequisites.length": [0, 2000 * 1999],
            "prerequisites[i]": [0, 1999]},
 "story": {
   "title": "The Build Order",
   "brief": "<p>Knowing the plan can be finished is not a schedule. The program office "
            "needs the order itself: every project, each one placed after everything it "
            "depends on, so the groups can be staffed in sequence.</p>"
            "<p>Same numbering, same dependencies — <code>[a, b]</code> means "
            "<code>b</code> before <code>a</code>. Return any valid order of all "
            "<code>numCourses</code> projects. If the plan contains a dependency loop, "
            "return an empty array.</p>",
   "directive": "Return an order in which all courses can be taken, or [] if impossible.",
   "reward": "The build order runs to forty pages. The last line is a single project with "
             "no name, only a number, and everything else exists to make it possible."
 },
 "spec": {
   "statement": "<p>There are a total of <code>numCourses</code> courses you have to take, "
                "labeled from <code>0</code> to <code>numCourses - 1</code>. You are given "
                "an array <code>prerequisites</code> where <code>prerequisites[i] = "
                "[a<sub>i</sub>, b<sub>i</sub>]</code> indicates that you "
                "<strong>must</strong> take course <code>b<sub>i</sub></code> first if you "
                "want to take course <code>a<sub>i</sub></code>.</p>"
                "<p>Return <em>the ordering of courses you should take to finish all "
                "courses</em>. If there are many valid answers, return <strong>any</strong> "
                "of them. If it is impossible to finish all courses, return <strong>an "
                "empty array</strong>.</p>",
   "examples": [
     {"input": "numCourses = 2, prerequisites = [[1,0]]", "output": "[0,1]",
      "explain": "There are a total of 2 courses to take. To take course 1 you should have "
                 "finished course 0. So the correct course order is [0,1]."},
     {"input": "numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]", "output": "[0,2,1,3]",
      "explain": "Course 3 needs both 1 and 2, which both need 0. So one correct order is "
                 "[0,1,2,3]; another is [0,2,1,3]."},
     {"input": "numCourses = 1, prerequisites = []", "output": "[0]", "explain": None},
   ],
   "constraints": ["1 <= numCourses <= 2000",
                   "0 <= prerequisites.length <= numCourses * (numCourses - 1)",
                   "prerequisites[i].length == 2", "0 <= a_i, b_i < numCourses",
                   "a_i != b_i", "All the pairs [a_i, b_i] are distinct."],
 },
 "starters": {
   "java": "class Solution {\n    public int[] findOrder(int numCourses, int[][] prerequisites) {\n        \n    }\n}",
   "python": "class Solution:\n    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findOrder", "args": ["numCourses", "prerequisites"],
           "arg_types": {"numCourses": "int", "prerequisites": "int[][]"},
           "compare": "custom:topological_order",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 3000}},
 "tests": course_tests([
     (2, [[1, 0]], True), (4, [[1, 0], [2, 0], [3, 1], [3, 2]], True), (1, [], True),
     (2, [[1, 0], [0, 1]], False), (3, [], False),
     (3, [[1, 0], [2, 1], [0, 2]], False),
     (3, [[0, 1], [0, 2], [1, 2]], False),
     (6, [[5, 4], [4, 3], [3, 2], [2, 1], [1, 0]], False),
     (7, [[1, 0], [2, 1], [4, 3], [5, 4], [3, 5], [6, 0]], False),
     *[(n, random_dag(n, m), False) for n, m in ((8, 12), (15, 50), (40, 300), (60, 1770))],
     *[(n, add_back_edge(n, random_dag(n, m)), False) for n, m in ((10, 25), (40, 200))],
     (2000, CS_CHAIN, False), (2000, CS_CHAIN + [[0, 1999]], False),
     (2000, CS2_DAG, False), (2000, CS2_DAG_CYCLE, False),
     (2000, CS_LAYERED, False),
 ], kahn),
 "hints": [
   "A valid order is a <em>topological sort</em> of the dependency graph. It exists "
   "exactly when the graph has no cycle — the question from the last mission.",
   "Kahn's algorithm builds the order directly: start with every course whose in-degree "
   "is 0, and append each course to the answer when you pop it. If the answer ends up "
   "shorter than numCourses, some courses sit on a cycle: return [].",
   "With DFS instead: append a course to the answer when it <em>finishes</em> (after all "
   "its prerequisites). Following course -> prerequisite edges, that post-order is already "
   "prerequisite-first. Both are O(V + E). Watch the edge direction: [a, b] means b comes "
   "before a.",
 ],
 "complexity": {"time": "O(V + E)", "space": "O(V + E)"},
 "viz": "graph-bfs", "viz_input": {"mode": "topo", "order": True, "n": 6,
                                   "pre": [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3], [5, 2]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[] findOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> next = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
        int[] indeg = new int[numCourses];
        for (int[] p : prerequisites) {
            next.get(p[1]).add(p[0]);
            indeg[p[0]]++;
        }
        int[] order = new int[numCourses];
        int head = 0, tail = 0;
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) order[tail++] = i;
        while (head < tail) {
            int c = order[head++];
            for (int d : next.get(c)) if (--indeg[d] == 0) order[tail++] = d;
        }
        return tail == numCourses ? order : new int[0];
    }
}""",
   "python": """class Solution:
    def findOrder(self, numCourses, prerequisites):
        need = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            need[a].append(b)
        state = [0] * numCourses
        order = []

        def visit(c):
            if state[c] == 1:
                return False
            if state[c] == 2:
                return True
            state[c] = 1
            for p in need[c]:
                if not visit(p):
                    return False
            state[c] = 2
            order.append(c)
            return True

        for c in range(numCourses):
            if not visit(c):
                return []
        return order""",
 },
 "wrong": {
   "note": "Builds the edges the wrong way round (course -> prerequisite) and runs Kahn's "
           "algorithm on that, which returns the order exactly reversed.",
   "java": """import java.util.*;

class Solution {
    public int[] findOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> next = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
        int[] indeg = new int[numCourses];
        for (int[] p : prerequisites) {
            next.get(p[0]).add(p[1]);
            indeg[p[1]]++;
        }
        int[] order = new int[numCourses];
        int head = 0, tail = 0;
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) order[tail++] = i;
        while (head < tail) {
            int c = order[head++];
            for (int d : next.get(c)) if (--indeg[d] == 0) order[tail++] = d;
        }
        return tail == numCourses ? order : new int[0];
    }
}""",
 },
 "slow": {
   "note": "Correct post-order DFS, but it only guards against cycles and never skips a "
           "course already placed, so it re-walks shared prerequisites exponentially.",
   "java": """import java.util.*;

class Solution {
    private List<List<Integer>> need;
    private boolean[] onPath, placed;
    private List<Integer> order;

    public int[] findOrder(int numCourses, int[][] prerequisites) {
        need = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) need.add(new ArrayList<>());
        for (int[] p : prerequisites) need.get(p[0]).add(p[1]);
        onPath = new boolean[numCourses];
        placed = new boolean[numCourses];
        order = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) if (!dfs(i)) return new int[0];
        int[] out = new int[numCourses];
        for (int i = 0; i < numCourses; i++) out[i] = order.get(i);
        return out;
    }

    private boolean dfs(int c) {
        if (onPath[c]) return false;
        onPath[c] = true;
        for (int p : need.get(c)) if (!dfs(p)) return false;
        onPath[c] = false;
        if (!placed[c]) {
            placed[c] = true;
            order.add(c);
        }
        return true;
    }
}""",
 },
}


def forest_with_cycle(n):
    """n - 1 edges, yet not a tree: one component holds a cycle, another is cut off."""
    k = n // 2
    a = tree_edges(k)
    a = add_random_edges(k, a, 1)
    b = tree_edges(n - k, base=k)
    edges = a + b
    rng.shuffle(edges)
    assert len(edges) == n - 1
    return edges


VT_TREE = tree_edges(2000)
VT_PATH = [[i, i + 1] for i in range(1999)]
rng.shuffle(VT_PATH)


def vt_tests(cases):
    return [t({"n": n, "edges": e}, valid_tree(n, e), vis) for n, e, vis in cases]


M_TREE = {
 "id": "graph-valid-tree",
 "limits": {"n": [1, 2000], "edges.length": [0, 5000], "edges[i]": [0, 1999]},
 "story": {
   "title": "A Silent Relay Tree",
   "brief": "<p>The colonies' new relay network must stay quiet. A broadcast that finds a "
            "loop circles it forever, growing louder each lap until anyone listening "
            "between the stars can triangulate it. And a station that is cut off is worse "
            "than useless: it will try to shout.</p>"
            "<p>There are <code>n</code> stations, <code>0</code> to <code>n - 1</code>, "
            "and a list of two-way links. Approve the design only if it is a "
            "<strong>tree</strong>: every station reachable from every other, and no loop "
            "anywhere.</p>",
   "directive": "Return true if the edges make a valid tree.",
   "reward": "Two designs rejected, one approved. The approved network has exactly one "
             "route between any two stations, and nothing it carries can come back to "
             "the place it started."
 },
 "spec": {
   "statement": "<p>You have a graph of <code>n</code> nodes labeled from <code>0</code> "
                "to <code>n - 1</code>. You are given an integer <code>n</code> and a list "
                "of <code>edges</code> where <code>edges[i] = [a<sub>i</sub>, "
                "b<sub>i</sub>]</code> indicates that there is an undirected edge between "
                "nodes <code>a<sub>i</sub></code> and <code>b<sub>i</sub></code> in the "
                "graph.</p>"
                "<p>Return <code>true</code> <em>if the edges of the given graph make up a "
                "valid tree, and</em> <code>false</code> <em>otherwise</em>.</p>",
   "examples": [
     {"input": "n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]", "output": "true", "explain": None},
     {"input": "n = 5, edges = [[0,1],[1,2],[2,3],[1,3],[1,4]]", "output": "false",
      "explain": "1, 2 and 3 form a cycle."},
   ],
   "constraints": ["1 <= n <= 2000", "0 <= edges.length <= 5000", "edges[i].length == 2",
                   "0 <= a_i, b_i < n", "a_i != b_i",
                   "There are no self-loops or repeated edges."],
 },
 "starters": {
   "java": "class Solution {\n    public boolean validTree(int n, int[][] edges) {\n        \n    }\n}",
   "python": "class Solution:\n    def validTree(self, n: int, edges: List[List[int]]) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "validTree", "args": ["n", "edges"],
           "arg_types": {"n": "int", "edges": "int[][]"}, "compare": "exact"},
 "tests": vt_tests([
     (5, [[0, 1], [0, 2], [0, 3], [1, 4]], True),
     (5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]], True),
     (1, [], False), (2, [], False), (2, [[1, 0]], False),
     (4, [[0, 1], [2, 3]], False),
     (4, [[0, 1], [1, 2], [2, 0]], False),
     (3, [[0, 1], [1, 2]], False),
     (6, [[0, 1], [0, 2], [3, 4], [4, 5], [5, 3]], False),
     (10, tree_edges(10), False), (50, tree_edges(50), False),
     (100, tree_edges(100)[:-1], False),
     (100, forest_with_cycle(100), False),
     (60, add_random_edges(60, tree_edges(60), 1), False),
     (2000, VT_TREE, False), (2000, VT_PATH, False),
     (2000, add_random_edges(2000, VT_TREE, 1), False),
     (2000, forest_with_cycle(2000), False),
     (2000, add_random_edges(2000, VT_TREE, 3000), False),
 ]),
 "hints": [
   "A tree on n nodes has two properties: it is connected, and it has no cycle. Checking "
   "only one of them is the usual mistake — a forest has no cycle, and a cycle plus an "
   "isolated node can still have n - 1 edges.",
   "Neat fact: a graph with exactly n - 1 edges is a tree if and only if it is connected. "
   "So first reject edges.length != n - 1, then check that one search from node 0 reaches "
   "all n nodes.",
   "Union-find also works: for each edge, if both ends already share a root, it closes a "
   "cycle — return false; otherwise union them. At the end, the graph is a tree iff "
   "exactly one component remains (n - 1 successful unions). O(n + E · α(n)).",
 ],
 "complexity": {"time": "O(n + E)", "space": "O(n + E)"},
 "viz": "graph-bfs", "viz_input": {"mode": "union", "goal": "tree", "n": 6,
                                   "edges": [[0, 1], [0, 2], [3, 4], [1, 3], [2, 5], [4, 1]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean validTree(int n, int[][] edges) {
        if (edges.length != n - 1) return false;
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            adj.get(e[1]).add(e[0]);
        }
        boolean[] seen = new boolean[n];
        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(0);
        seen[0] = true;
        int reached = 1;
        while (!stack.isEmpty()) {
            int x = stack.pop();
            for (int y : adj.get(x))
                if (!seen[y]) {
                    seen[y] = true;
                    reached++;
                    stack.push(y);
                }
        }
        return reached == n;
    }
}""",
   "python": """class Solution:
    def validTree(self, n, edges):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
        return len(edges) == n - 1""",
 },
 "wrong": {
   "note": "Checks only for a cycle (union-find) and forgets connectivity, so a forest of "
           "separate trees is accepted.",
   "java": """class Solution {
    private int[] parent;

    public boolean validTree(int n, int[][] edges) {
        parent = new int[n];
        for (int i = 0; i < n; i++) parent[i] = i;
        for (int[] e : edges) {
            int a = find(e[0]), b = find(e[1]);
            if (a == b) return false;
            parent[a] = b;
        }
        return true;
    }

    private int find(int x) {
        while (parent[x] != x) x = parent[x] = parent[parent[x]];
        return x;
    }
}""",
 },
}


def cc_tests(cases):
    return [t({"n": n, "edges": e}, bfs_components(n, e), vis) for n, e, vis in cases]


def random_graph_edges(n, m):
    have = {}
    while len(have) < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            have.setdefault(edge_key(a, b), None)
    out = [[a, b] for a, b in have]  # LeetCode 323 writes every edge as a_i <= b_i
    rng.shuffle(out)
    return out


M_COMPONENTS = {
 "id": "number-of-connected-components-in-an-undirected-graph",
 "limits": {"n": [1, 2000], "edges.length": [1, 5000], "edges[i]": [0, 1999]},
 "story": {
   "title": "Who Can Hear Whom",
   "brief": "<p>The evacuation fleet is scattered across the outer system, and the links "
            "between ships are patchy: tight-beam lasers, line of sight only. A message "
            "passes from ship to ship along links, so any two ships joined by a chain of "
            "links can coordinate.</p>"
            "<p>There are <code>n</code> ships, <code>0</code> to <code>n - 1</code>, and "
            "a list of two-way links. How many separate groups are there — groups that "
            "cannot hear each other at all?</p>",
   "directive": "Return the number of connected components.",
   "reward": "Fourteen groups. Twelve can be joined with one relay each; two are so far "
             "out that the only way to reach them is to send a ship."
 },
 "spec": {
   "statement": "<p>You have a graph of <code>n</code> nodes. You are given an integer "
                "<code>n</code> and an array <code>edges</code> where <code>edges[i] = "
                "[a<sub>i</sub>, b<sub>i</sub>]</code> indicates that there is an edge "
                "between <code>a<sub>i</sub></code> and <code>b<sub>i</sub></code> in the "
                "graph.</p>"
                "<p>Return <em>the number of connected components in the graph</em>.</p>",
   "examples": [
     {"input": "n = 5, edges = [[0,1],[1,2],[3,4]]", "output": "2", "explain": None},
     {"input": "n = 5, edges = [[0,1],[1,2],[2,3],[3,4]]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= n <= 2000", "1 <= edges.length <= 5000", "edges[i].length == 2",
                   "0 <= a_i <= b_i < n", "a_i != b_i", "There are no repeated edges."],
 },
 "starters": {
   "java": "class Solution {\n    public int countComponents(int n, int[][] edges) {\n        \n    }\n}",
   "python": "class Solution:\n    def countComponents(self, n: int, edges: List[List[int]]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "countComponents", "args": ["n", "edges"],
           "arg_types": {"n": "int", "edges": "int[][]"}, "compare": "exact"},
 "tests": cc_tests([
     (5, [[0, 1], [1, 2], [3, 4]], True),
     (5, [[0, 1], [1, 2], [2, 3], [3, 4]], True),
     (2, [[0, 1]], False),
     (3, [[0, 1], [1, 2], [0, 2]], False),
     (6, [[0, 1], [1, 2], [0, 2], [3, 4], [4, 5], [3, 5]], False),
     (10, [[0, 1]], False),
     (4, [[2, 3], [1, 2], [1, 3]], False),
     *[(n, random_graph_edges(n, m), False)
       for n, m in ((10, 6), (20, 25), (50, 40), (100, 150), (300, 250))],
     (2000, random_graph_edges(2000, 5000), False),
     (2000, random_graph_edges(2000, 1500), False),
     (2000, [[i, i + 1] for i in range(1999)], False),
     (2000, random_graph_edges(400, 4000), False),
 ]),
 "hints": [
   "Each search (DFS or BFS) started from an unvisited node discovers exactly one "
   "component. Count how many searches you start.",
   "Union-find view: start with n components, one per node. Every edge that joins two "
   "<em>different</em> components merges them: components--. An edge inside a component "
   "changes nothing — which is why n - edges.length is wrong as soon as there is a "
   "cycle.",
   "Union-find with path compression (and optionally union by rank): for each edge, "
   "ra = find(a), rb = find(b); if ra != rb then parent[ra] = rb and count--. Return "
   "count. O(n + E · α(n)).",
 ],
 "complexity": {"time": "O(n + E · α(n))", "space": "O(n)"},
 "viz": "graph-bfs", "viz_input": {"mode": "union", "goal": "count", "n": 7,
                                   "edges": [[0, 1], [1, 2], [3, 4], [0, 2], [5, 6], [4, 5]]},
 "reference": {
   "java": """class Solution {
    private int[] parent;

    public int countComponents(int n, int[][] edges) {
        parent = new int[n];
        for (int i = 0; i < n; i++) parent[i] = i;
        int count = n;
        for (int[] e : edges) {
            int a = find(e[0]), b = find(e[1]);
            if (a != b) {
                parent[a] = b;
                count--;
            }
        }
        return count;
    }

    private int find(int x) {
        while (parent[x] != x) x = parent[x] = parent[parent[x]];
        return x;
    }
}""",
   "python": """class Solution:
    def countComponents(self, n, edges):
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = [False] * n

        def dfs(x):
            seen[x] = True
            for y in adj[x]:
                if not seen[y]:
                    dfs(y)

        count = 0
        for x in range(n):
            if not seen[x]:
                count += 1
                dfs(x)
        return count""",
 },
 "wrong": {
   "note": "Returns n - edges.length — right for a forest, but every edge inside a cycle "
           "is subtracted although it merges nothing.",
   "java": """class Solution {
    public int countComponents(int n, int[][] edges) {
        return n - edges.length;
    }
}""",
 },
}


def rc_tests(cases):
    return [t({"edges": e}, redundant(e), vis) for e, vis in cases]


def big_cycle(n):
    edges = [sorted([i, i + 1]) for i in range(1, n)] + [[1, n]]
    rng.shuffle(edges)
    return edges


M_REDUNDANT = {
 "id": "redundant-connection",
 "limits": {"edges.length": [3, 1000], "edges[i]": [1, 1000]},
 "story": {
   "title": "Cut the Echo",
   "brief": "<p>The approved relay tree went live. Weeks later the listening posts pick up "
            "a faint echo: a technician has added one extra link, and the network now "
            "contains a loop.</p>"
            "<p>The link log lists every link in the order it was made, stations numbered "
            "<code>1</code> to <code>n</code>, with <code>n</code> links in total — a tree "
            "plus one. Remove one link so the network is a tree again. Several links on "
            "the loop would do; cut the one that was made <strong>last</strong>.</p>",
   "directive": "Return the edge that can be removed so the graph becomes a tree; if "
                "several qualify, the one that occurs last in the input.",
   "reward": "The echo stops mid-word. The technician swears the link was ordered from "
             "above. Nobody above admits to it."
 },
 "spec": {
   "statement": "<p>In this problem, a tree is an <strong>undirected graph</strong> that is "
                "connected and has no cycles.</p>"
                "<p>You are given a graph that started as a tree with <code>n</code> nodes "
                "labeled from <code>1</code> to <code>n</code>, with one additional edge "
                "added. The added edge has two <strong>different</strong> vertices chosen "
                "from <code>1</code> to <code>n</code>, and was not an edge that already "
                "existed. The graph is represented as an array <code>edges</code> of length "
                "<code>n</code> where <code>edges[i] = [a<sub>i</sub>, b<sub>i</sub>]</code> "
                "indicates that there is an edge between nodes <code>a<sub>i</sub></code> "
                "and <code>b<sub>i</sub></code> in the graph.</p>"
                "<p>Return <em>an edge that can be removed so that the resulting graph is a "
                "tree of</em> <code>n</code> <em>nodes</em>. If there are multiple answers, "
                "return the answer that occurs last in the input.</p>",
   "examples": [
     {"input": "edges = [[1,2],[1,3],[2,3]]", "output": "[2,3]", "explain": None},
     {"input": "edges = [[1,2],[2,3],[3,4],[1,4],[1,5]]", "output": "[1,4]", "explain": None},
   ],
   "constraints": ["n == edges.length", "3 <= n <= 1000", "edges[i].length == 2",
                   "1 <= a_i < b_i <= edges.length", "a_i != b_i",
                   "There are no repeated edges.", "The given graph is connected."],
 },
 "starters": {
   "java": "class Solution {\n    public int[] findRedundantConnection(int[][] edges) {\n        \n    }\n}",
   "python": "class Solution:\n    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findRedundantConnection", "args": ["edges"],
           "arg_types": {"edges": "int[][]"}, "compare": "exact"},
 "tests": rc_tests([
     ([[1, 2], [1, 3], [2, 3]], True),
     ([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]], True),
     ([[1, 2], [2, 3], [1, 3]], False),
     ([[2, 3], [1, 3], [1, 2], [3, 4]], False),
     ([[1, 4], [3, 4], [1, 3], [1, 2], [4, 5]], False),
     ([[3, 4], [1, 2], [2, 4], [3, 5], [2, 5]], False),
     *[(redundant_case(n), False) for n in (4, 6, 10, 25, 60, 200)],
     (big_cycle(1000), False),
     (redundant_case(1000), False),
     (redundant_case(1000), False),
 ]),
 "hints": [
   "Add the edges one at a time, in order. Exactly one edge will join two nodes that "
   "are already connected — the edge that closes the cycle. Because you go in input "
   "order, it is also the last edge of the cycle to appear, which is the answer.",
   "\"Are a and b already connected?\" asked n times is what union-find is for: find(a) "
   "== find(b) means yes.",
   "parent[i] = i for 1..n. For each [a, b]: ra = find(a), rb = find(b); if ra == rb "
   "return [a, b]; else parent[ra] = rb. With path compression this is O(n · α(n)). "
   "(A DFS per edge also works at this size, in O(n²).)",
 ],
 "complexity": {"time": "O(n · α(n))", "space": "O(n)"},
 "viz": "graph-bfs", "viz_input": {"mode": "union", "goal": "redundant",
                                   "edges": [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]},
 "reference": {
   "java": """class Solution {
    private int[] parent;

    public int[] findRedundantConnection(int[][] edges) {
        parent = new int[edges.length + 1];
        for (int i = 0; i < parent.length; i++) parent[i] = i;
        for (int[] e : edges) {
            int a = find(e[0]), b = find(e[1]);
            if (a == b) return e;
            parent[a] = b;
        }
        return new int[0];
    }

    private int find(int x) {
        while (parent[x] != x) x = parent[x] = parent[parent[x]];
        return x;
    }
}""",
   "python": """class Solution:
    def findRedundantConnection(self, edges):
        parent = list(range(len(edges) + 1))

        def find(x):
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return [a, b]
            parent[ra] = rb""",
 },
 "wrong": {
   "note": "Finds the cycle correctly but returns its FIRST edge in input order instead of "
           "the last.",
   "java": """import java.util.*;

class Solution {
    public int[] findRedundantConnection(int[][] edges) {
        int n = edges.length;
        int[] deg = new int[n + 1];
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            adj.get(e[1]).add(e[0]);
            deg[e[0]]++;
            deg[e[1]]++;
        }
        // Peel leaves until only the cycle is left.
        boolean[] gone = new boolean[n + 1];
        Deque<Integer> q = new ArrayDeque<>();
        for (int i = 1; i <= n; i++) if (deg[i] == 1) q.add(i);
        while (!q.isEmpty()) {
            int x = q.poll();
            gone[x] = true;
            for (int y : adj.get(x)) if (!gone[y] && --deg[y] == 1) q.add(y);
        }
        for (int[] e : edges) if (!gone[e[0]] && !gone[e[1]]) return e;
        return new int[0];
    }
}""",
 },
}


def ladder_dists(begin, words):
    """BFS word counts from begin over the list (begin counts as 1)."""
    buckets = {}
    for w in list(words) + [begin]:
        for i in range(len(w)):
            buckets.setdefault(w[:i] + "*" + w[i + 1:], []).append(w)
    dist = {begin: 1}
    q = deque([begin])
    while q:
        w = q.popleft()
        for i in range(len(w)):
            for x in buckets[w[:i] + "*" + w[i + 1:]]:
                if x not in dist:
                    dist[x] = dist[w] + 1
                    q.append(x)
    return dist


def ladder_far(begin, words):
    """(begin, farthest reachable word, words) — a long shortest ladder."""
    d = ladder_dists(begin, words)
    end = max((w for w in words if w != begin), key=lambda w: (d.get(w, 0), w))
    return begin, end, words


def ladder_isolated(begin, words):
    """(begin, a word in the list the begin word can never reach, words)."""
    d = ladder_dists(begin, words)
    cut = [w for w in words if w not in d]
    return begin, cut[len(cut) // 2], words


WL_DENSE = ["".join(p) for p in itertools.product("abcdef", repeat=3)]
_BIG10 = {}
while len(_BIG10) < 5000:
    _BIG10.setdefault("dfp" + "".join(rng.choice("abcde") for _ in range(7)), None)
WL_BIG10 = list(_BIG10)
WL_BIG6 = words_over(5000, "abcde", 6)


def wl_tests(cases):
    return [t({"beginWord": b, "endWord": e, "wordList": w}, ladder(b, e, w), vis)
            for (b, e, w), vis in cases]


M_LADDER = {
 "id": "word-ladder",
 "limits": {"beginWord.length": [1, 10], "wordList.length": [1, 5000]},
 "story": {
   "title": "The Wake That Ends Here",
   "brief": "<p>The last entry in the table is the one the Director has been waiting for. "
            "It is a wake whose far end is the Sun.</p>"
            "<p>The chart names every star with a designation of glyphs, and the "
            "linguists have found the rule behind the names: a curvature ship's single "
            "jump joins two stars whose designations differ in <strong>exactly one</strong> "
            "glyph. Every star along a wake must be on the chart.</p>"
            "<p>You have the designation of the wake's origin (<code>beginWord</code>), "
            "Sol's designation (<code>endWord</code>) and the list of charted "
            "designations (<code>wordList</code>). The origin itself need not be charted; "
            "Sol must be. How many stars lie on the <em>shortest</em> chain from origin "
            "to Sol, counting both ends? If no chain exists, answer 0.</p>",
   "directive": "Return the number of words in the shortest transformation sequence, or 0.",
   "reward": "Eight stars. Whoever made the wake did not wander or explore. They took the "
             "shortest route the chart allows, straight to the Sun — and left the same way."
 },
 "spec": {
   "statement": "<p>A <strong>transformation sequence</strong> from word "
                "<code>beginWord</code> to word <code>endWord</code> using a dictionary "
                "<code>wordList</code> is a sequence of words <code>beginWord -&gt; "
                "s<sub>1</sub> -&gt; s<sub>2</sub> -&gt; ... -&gt; s<sub>k</sub></code> "
                "such that:</p>"
                "<ul><li>Every adjacent pair of words differs by a single letter.</li>"
                "<li>Every <code>s<sub>i</sub></code> for <code>1 &lt;= i &lt;= k</code> is "
                "in <code>wordList</code>. Note that <code>beginWord</code> does not need "
                "to be in <code>wordList</code>.</li>"
                "<li><code>s<sub>k</sub> == endWord</code></li></ul>"
                "<p>Given two words, <code>beginWord</code> and <code>endWord</code>, and a "
                "dictionary <code>wordList</code>, return <em>the <strong>number of "
                "words</strong> in the <strong>shortest transformation sequence</strong> "
                "from</em> <code>beginWord</code> <em>to</em> <code>endWord</code><em>, or "
                "</em><code>0</code><em> if no such sequence exists.</em></p>",
   "examples": [
     {"input": 'beginWord = "hit", endWord = "cog", wordList = ["hot","dot","dog","lot","log","cog"]',
      "output": "5",
      "explain": 'One shortest transformation sequence is "hit" -> "hot" -> "dot" -> "dog" '
                 '-> "cog", which is 5 words long.'},
     {"input": 'beginWord = "hit", endWord = "cog", wordList = ["hot","dot","dog","lot","log"]',
      "output": "0",
      "explain": 'The endWord "cog" is not in wordList, therefore there is no valid '
                 "transformation sequence."},
   ],
   "constraints": ["1 <= beginWord.length <= 10", "endWord.length == beginWord.length",
                   "1 <= wordList.length <= 5000", "wordList[i].length == beginWord.length",
                   "beginWord, endWord, and wordList[i] consist of lowercase English letters.",
                   "beginWord != endWord", "All the words in wordList are unique."],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int ladderLength(String beginWord, String endWord, List<String> wordList) {\n        \n    }\n}",
   "python": "class Solution:\n    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:\n        pass",
 },
 "judge": {"kind": "function", "entry": "ladderLength", "args": ["beginWord", "endWord", "wordList"],
           "arg_types": {"beginWord": "string", "endWord": "string", "wordList": "List<String>"},
           "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 1000, "python": 10000}},
 "tests": wl_tests([
     (("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), True),
     (("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), True),
     (("a", "c", ["a", "b", "c"]), False),
     (("hot", "dog", ["hot", "dog"]), False),
     (("hot", "dog", ["hot", "dog", "dot"]), False),
     (("lost", "cost", ["most", "fist", "lost", "cost", "fish"]), False),
     (("leet", "code", ["lest", "leet", "lose", "code", "lode", "robe", "lost"]), False),
     (("aaa", "ccc", ["aab", "abb", "bbb", "bbc", "bcc", "ccc", "aac", "acc"]), False),
     (("ab", "cd", ["ad", "cd", "cb"]), False),
     *[(ladder_case(n, LOWER[:k], L), False)
       for n, k, L in ((8, 3, 2), (20, 3, 3), (40, 4, 3), (60, 3, 4), (120, 4, 4), (300, 5, 4))],
     *[(ladder_far("".join(rng.choice("abc") for _ in range(L)), words_over(n, "abc", L)), False)
       for n, L in ((30, 4), (100, 5), (200, 6))],
     (ladder_far("aaa", WL_DENSE), False),
     (("aaa", "fff", WL_DENSE), False),
     (ladder_far("dfp" + "a" * 7, WL_BIG10), False),
     (ladder_isolated("dfp" + "a" * 7, WL_BIG10), False),
     (ladder_far("abcdea", WL_BIG6), False),
     (("abcdea", "zzzzzz", WL_BIG6), False),
 ]),
 "hints": [
   "Words are nodes; two words are joined when they differ in one letter. The question "
   "is the length of the shortest path — and on an unweighted graph that is a "
   "breadth-first search, never a DFS (a DFS finds <em>a</em> path, not the shortest; "
   "making it try every path is exponential).",
   "Do not compare every pair of words to build the graph. Generate neighbours instead: "
   "for each position, try the other 25 letters and keep the results that are in a hash "
   "set of the word list. Or bucket words by pattern: \"hot\" belongs to \"*ot\", \"h*t\" "
   "and \"ho*\", and words sharing a bucket are neighbours.",
   "BFS from beginWord with a level counter starting at 1. Remove a word from the set (or "
   "mark it seen) when you enqueue it, so it is never enqueued twice. Return the level "
   "when you pop endWord; 0 if the queue runs dry (or endWord was never in the list). "
   "O(N · L²) with buckets, O(N · L · 26) with letter swaps.",
 ],
 "complexity": {"time": "O(N · L²)", "space": "O(N · L²)"},
 "viz": "graph-bfs", "viz_input": {"mode": "ladder", "begin": "hit", "end": "cog",
                                   "words": ["hot", "dot", "dog", "lot", "log", "cog"]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> unseen = new HashSet<>(wordList);
        if (!unseen.contains(endWord)) return 0;
        unseen.remove(beginWord);
        Deque<String> q = new ArrayDeque<>();
        q.add(beginWord);
        int level = 1;
        while (!q.isEmpty()) {
            for (int s = q.size(); s > 0; s--) {
                String w = q.poll();
                if (w.equals(endWord)) return level;
                char[] cs = w.toCharArray();
                for (int i = 0; i < cs.length; i++) {
                    char keep = cs[i];
                    for (char ch = 'a'; ch <= 'z'; ch++) {
                        if (ch == keep) continue;
                        cs[i] = ch;
                        String nxt = new String(cs);
                        if (unseen.remove(nxt)) q.add(nxt);
                    }
                    cs[i] = keep;
                }
            }
            level++;
        }
        return 0;
    }
}""",
   "python": """from collections import defaultdict, deque


class Solution:
    def ladderLength(self, beginWord, endWord, wordList):
        if endWord not in wordList:
            return 0
        buckets = defaultdict(list)
        for w in wordList + [beginWord]:
            for i in range(len(w)):
                buckets[w[:i] + "*" + w[i + 1:]].append(w)
        seen = {beginWord}
        q = deque([beginWord])
        level = 1
        while q:
            for _ in range(len(q)):
                w = q.popleft()
                if w == endWord:
                    return level
                for i in range(len(w)):
                    key = w[:i] + "*" + w[i + 1:]
                    for x in buckets[key]:
                        if x not in seen:
                            seen.add(x)
                            q.append(x)
                    buckets[key] = []
            level += 1
        return 0""",
 },
 "wrong": {
   "note": "Searches depth-first and returns the length of the FIRST chain it finds, "
           "which is a chain — not the shortest one.",
   "java": """import java.util.*;

class Solution {
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> words = new HashSet<>(wordList);
        if (!words.contains(endWord)) return 0;
        Set<String> seen = new HashSet<>();
        seen.add(beginWord);
        return dfs(beginWord, endWord, words, seen);
    }

    private int dfs(String w, String end, Set<String> words, Set<String> seen) {
        if (w.equals(end)) return 1;
        char[] cs = w.toCharArray();
        for (int i = 0; i < cs.length; i++) {
            char keep = cs[i];
            for (char ch = 'a'; ch <= 'z'; ch++) {
                if (ch == keep) continue;
                cs[i] = ch;
                String nxt = new String(cs);
                if (words.contains(nxt) && seen.add(nxt)) {
                    int got = dfs(nxt, end, words, seen);
                    if (got > 0) return got + 1;
                }
            }
            cs[i] = keep;
        }
        return 0;
    }
}""",
 },
 "slow": {
   "note": "Correct, but explores every simple chain depth-first and keeps the shortest — "
           "exponential once the words are densely connected.",
   "java": """import java.util.*;

class Solution {
    private int best = 0;

    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> words = new HashSet<>(wordList);
        if (!words.contains(endWord)) return 0;
        Set<String> path = new HashSet<>();
        path.add(beginWord);
        explore(beginWord, endWord, words, path, 1);
        return best;
    }

    private void explore(String w, String end, Set<String> words, Set<String> path, int len) {
        if (w.equals(end)) {
            if (best == 0 || len < best) best = len;
            return;
        }
        char[] cs = w.toCharArray();
        for (int i = 0; i < cs.length; i++) {
            char keep = cs[i];
            for (char ch = 'a'; ch <= 'z'; ch++) {
                if (ch == keep) continue;
                cs[i] = ch;
                String nxt = new String(cs);
                if (words.contains(nxt) && path.add(nxt)) {
                    explore(nxt, end, words, path, len + 1);
                    path.remove(nxt);
                }
            }
            cs[i] = keep;
        }
    }
}""",
 },
}


MISSIONS = [M_ISLANDS, M_AREA, M_CLONE, M_WALLS, M_ORANGES, M_PACIFIC, M_SURROUNDED,
            M_COURSE, M_COURSE2, M_TREE, M_COMPONENTS, M_REDUNDANT, M_LADDER]

CINEMATIC = {
 "codename": "CURVATURE WAKE",
 "title": "End of Chapter Eleven",
 "text": "The map is finished. Every wake, every crossing, every sealed domain, every star "
         "that can be reached from every other.\n\n"
         "The wake that ends here is eight stars long, and it is straight. Whoever made it "
         "came directly to the Sun along the shortest route the chart allows, looked, and "
         "went home the same way. Explorers take the long way round. Surveyors do not.\n\n"
         "Three weeks after the map is closed, the star at the far end of that wake — its "
         "origin — flickers. Not a flare. Something small has been fired from beside it: "
         "a speck of matter pushed to a hair below the speed of light. A photoid.\n\n"
         "It cannot bend space. It has to cross it, star to star, wherever the medium "
         "lets it pass, and every star it passes is a star it can destroy.\n\n"
         "The Director puts the map on the wall and asks the only questions left: how fast "
         "can it get here, which way will it come — and who is in its path?"
}

if __name__ == "__main__":
    apply(11, MISSIONS, cinematic=CINEMATIC)
