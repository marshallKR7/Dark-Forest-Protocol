#!/usr/bin/env python3
"""Chapter 17 — TWO-DIMENSIONAL FOIL, all 8 missions (Math & Geometry).

Every expected output comes from a solver cross-checked against an independent
computation on random small inputs: index formulas for rotation, a turtle walk
for the spiral, Python's big integers for Plus One and Multiply Strings,
Python's own float power for Pow(x, n), Floyd's cycle finder for Happy Number,
and an all-pairs search for Detect Squares.

Determinism: one seeded Random, and no test data built by iterating a set.
"""
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(17)
INT_MAX = 2**31 - 1


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


# ================================================================ solvers

def rotate(m):
    return [list(r) for r in zip(*m[::-1])]


def rotate_brute(m):
    n = len(m)
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            out[j][n - 1 - i] = m[i][j]
    return out


def spiral(m):
    out = []
    top, bot, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bot and left <= right:
        out += [m[top][c] for c in range(left, right + 1)]
        out += [m[r][right] for r in range(top + 1, bot + 1)]
        if top < bot:
            out += [m[bot][c] for c in range(right - 1, left - 1, -1)]
        if left < right:
            out += [m[r][left] for r in range(bot - 1, top, -1)]
        top, bot, left, right = top + 1, bot - 1, left + 1, right - 1
    return out


def spiral_brute(m):
    """A turtle that walks forward and turns right at walls or visited cells."""
    R, C = len(m), len(m[0])
    seen = [[False] * C for _ in range(R)]
    r = c = d = 0
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    out = []
    for _ in range(R * C):
        out.append(m[r][c])
        seen[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < R and 0 <= nc < C) or seen[nr][nc]:
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out


def set_zeroes(m):
    rows = {i for i, r in enumerate(m) if 0 in r}
    cols = {j for j in range(len(m[0])) if any(r[j] == 0 for r in m)}
    return [[0 if i in rows or j in cols else v for j, v in enumerate(r)] for i, r in enumerate(m)]


def set_zeroes_brute(m):
    zeros = [(i, j) for i, r in enumerate(m) for j, v in enumerate(r) if v == 0]
    out = [r[:] for r in m]
    for i, j in zeros:
        for k in range(len(m[0])):
            out[i][k] = 0
        for k in range(len(m)):
            out[k][j] = 0
    return out


def digit_sq(n):
    return sum(int(d) ** 2 for d in str(n))


def happy(n):
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n)
        n = digit_sq(n)
    return n == 1


def happy_brute(n):
    slow, fast = n, digit_sq(n)
    while fast != 1 and slow != fast:
        slow, fast = digit_sq(slow), digit_sq(digit_sq(fast))
    return fast == 1


def plus_one(digits):
    out = digits[:]
    for i in range(len(out) - 1, -1, -1):
        if out[i] < 9:
            out[i] += 1
            return out
        out[i] = 0
    return [1] + out


def plus_one_brute(digits):
    return [int(c) for c in str(int("".join(map(str, digits))) + 1)]


def fast_pow(x, n):
    if n < 0:
        x, n = 1 / x, -n
    out = 1.0
    while n:
        if n & 1:
            out *= x
        x *= x
        n >>= 1
    return out


def multiply(a, b):
    res = [0] * (len(a) + len(b))
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            p = int(a[i]) * int(b[j]) + res[i + j + 1]
            res[i + j + 1] = p % 10
            res[i + j] += p // 10
    s = "".join(map(str, res)).lstrip("0")
    return s or "0"


def squares_sim(ops, args):
    pts = Counter()
    out = []
    for op, a in zip(ops, args):
        if op == "DetectSquares":
            out.append(None)
        elif op == "add":
            pts[tuple(a[0])] += 1
            out.append(None)
        else:
            qx, qy = a[0]
            total = 0
            for (x, y), c in pts.items():
                if abs(x - qx) != abs(y - qy) or x == qx:
                    continue
                total += c * pts.get((x, qy), 0) * pts.get((qx, y), 0)
            out.append(total)
    return out


def squares_brute(ops, args):
    """Every ordered pair of stored points (with multiplicity) as the two side corners."""
    stored = []
    out = []
    for op, a in zip(ops, args):
        if op == "DetectSquares":
            out.append(None)
        elif op == "add":
            stored.append(tuple(a[0]))
            out.append(None)
        else:
            qx, qy = a[0]
            total = 0
            for i, p in enumerate(stored):
                for j, q in enumerate(stored):
                    if i == j:
                        continue
                    # p shares x with the query, q shares y; then the 4th corner (q.x, p.y).
                    if p[0] == qx and q[1] == qy and p[1] != qy and abs(p[1] - qy) == abs(q[0] - qx):
                        total += sum(1 for k, r in enumerate(stored)
                                     if k not in (i, j) and r == (q[0], p[1]))
            out.append(total)
    return out


# ============================================================= generators

def rmat(R, C, lo, hi):
    return [[rng.randint(lo, hi) for _ in range(C)] for _ in range(R)]


def zero_mat(R, C, p_zero, lo=-INT_MAX - 1, hi=INT_MAX):
    return [[0 if rng.random() < p_zero else rng.randint(lo, hi) or 1 for _ in range(C)] for _ in range(R)]


def squares_ops(n_ops, hi, p_add):
    ops, args = ["DetectSquares"], [[]]
    for _ in range(n_ops - 1):
        if rng.random() < p_add or len(ops) < 3:
            ops.append("add")
        else:
            ops.append("count")
        args.append([[rng.randint(0, hi), rng.randint(0, hi)]])
    return ops, args


def squares_bulk(adds, counts, hi):
    ops = ["DetectSquares"] + ["add"] * adds + ["count"] * counts
    args = [[]] + [[[rng.randint(0, hi), rng.randint(0, hi)]] for _ in range(adds + counts)]
    return ops, args


# ============================================================ self-checks

def _selfcheck():
    for k in range(1, 2001):
        assert happy(k) == happy_brute(k), k
    for _ in range(500):
        n = rng.randint(1, 6)
        m = rmat(n, n, -9, 9)
        assert rotate(m) == rotate_brute(m)

        m2 = rmat(rng.randint(1, 6), rng.randint(1, 6), -9, 9)
        assert spiral(m2) == spiral_brute(m2)

        m3 = [[rng.choice([0, 1, 2, 3]) for _ in range(rng.randint(1, 6))] for _ in range(1)]
        m3 = [[rng.choice([0, 1, 2, 3]) for _ in range(len(m3[0]))] for _ in range(rng.randint(1, 6))]
        assert set_zeroes(m3) == set_zeroes_brute(m3)

        k = rng.randint(1, 10**6)
        assert happy(k) == happy_brute(k)

        d = [rng.randint(1, 9)] + [rng.choice([9, 9, rng.randint(0, 9)]) for _ in range(rng.randint(0, 8))]
        assert plus_one(d) == plus_one_brute(d)

        x = rng.uniform(-3, 3)
        e = rng.randint(-12, 12)
        if x != 0 or e > 0:
            assert abs(fast_pow(x, e) - x ** e) <= 1e-9 * max(1.0, abs(x ** e))

        a, b = str(rng.randint(0, 10**12)), str(rng.randint(0, 10**12))
        assert multiply(a, b) == str(int(a) * int(b))

        ops, args = squares_ops(rng.randint(2, 18), 4, 0.6)
        assert squares_sim(ops, args) == squares_brute(ops, args), (ops, args)
    print("self-checks ok")


_selfcheck()


# ================================================================== missions

ROT_EX1 = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
ROT_EX2 = [[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]]

M_ROTATE = {
 "id": "rotate-image",
 "limits": {"matrix.length": [1, 20], "matrix[i]": [-1000, 1000]},
 "story": {
   "title": "Turning the Plate",
   "brief": "<p>The far-moon telescopes photograph the fold's edge as square images, but the "
            "camera mount was installed a quarter-turn off. Every image comes down rotated "
            "the wrong way.</p>"
            "<p>The image buffer is an <code>n x n</code> grid of brightness values. Rotate it "
            "90 degrees clockwise <em>in place</em> — the onboard computer has no memory to "
            "spare for a second copy.</p>",
   "directive": "Rotate the matrix 90 degrees clockwise, in place.",
   "reward": "The images come right. In the first one, the fold's edge is a perfectly straight "
             "line — far too straight to be natural."
 },
 "spec": {
   "statement": "<p>You are given an <code>n x n</code> 2D <code>matrix</code> representing an "
                "image, rotate the image by <strong>90</strong> degrees (clockwise).</p>"
                "<p>You have to rotate the image <strong>in-place</strong>, which means you "
                "have to modify the input 2D matrix directly. <strong>DO NOT</strong> allocate "
                "another 2D matrix and do the rotation.</p>",
   "examples": [
     {"input": "matrix = [[1,2,3],[4,5,6],[7,8,9]]", "output": "[[7,4,1],[8,5,2],[9,6,3]]", "explain": None},
     {"input": "matrix = [[5,1,9,11],[2,4,8,10],[13,3,6,7],[15,14,12,16]]",
      "output": "[[15,13,2,5],[14,3,4,1],[12,6,8,9],[16,7,10,11]]", "explain": None},
   ],
   "constraints": ["n == matrix.length == matrix[i].length", "1 <= n <= 20", "-1000 <= matrix[i][j] <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public void rotate(int[][] matrix) {\n        \n    }\n}",
   "python": "class Solution:\n    def rotate(self, matrix: List[List[int]]) -> None:\n"
             "        \"\"\"\n        Do not return anything, modify matrix in-place instead.\n        \"\"\"\n        pass",
 },
 "judge": {"kind": "inplace", "entry": "rotate", "args": ["matrix"], "inplace_arg": 0,
           "arg_types": {"matrix": "int[][]"}, "compare": "exact"},
 "tests": [t({"matrix": m}, rotate(m), vis) for m, vis in [
     (ROT_EX1, True), (ROT_EX2, True), ([[1]], False), ([[1, 2], [3, 4]], False),
     ([[-1000, 1000], [0, 7]], False),
     *[(rmat(n, n, -1000, 1000), False) for n in (5, 6, 7, 10, 19, 20)]]],
 "hints": [
   "Each element moves: (i, j) goes to (j, n - 1 - i). Doing that with a second matrix is "
   "easy — but you must work in place, so you need moves that do not overwrite values you "
   "still need.",
   "A clockwise quarter-turn is two simple in-place flips: transpose (swap matrix[i][j] with "
   "matrix[j][i] for j > i), then reverse every row. Reversing the columns instead turns it "
   "counter-clockwise.",
   "Or rotate layer by layer: for each ring, cycle four cells at a time (top -> right -> "
   "bottom -> left) with one temporary variable. Either way O(n²) time and O(1) extra space.",
 ],
 "complexity": {"time": "O(n²)", "space": "O(1)"},
 "viz": "geometry", "viz_input": {"mode": "rotate", "matrix": [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]},
 "reference": {
   "java": """class Solution {
    public void rotate(int[][] matrix) {
        int n = matrix.length;
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++) {
                int t = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = t;
            }
        for (int[] row : matrix)
            for (int l = 0, r = n - 1; l < r; l++, r--) {
                int t = row[l];
                row[l] = row[r];
                row[r] = t;
            }
    }
}""",
   "python": """class Solution:
    def rotate(self, matrix):
        n = len(matrix)
        l, r = 0, n - 1
        while l < r:
            for i in range(r - l):
                top, bottom = l, r
                tmp = matrix[top][l + i]
                matrix[top][l + i] = matrix[bottom - i][l]
                matrix[bottom - i][l] = matrix[bottom][r - i]
                matrix[bottom][r - i] = matrix[top + i][r]
                matrix[top + i][r] = tmp
            l, r = l + 1, r - 1""",
 },
 "wrong": {
   "note": "Transposes, then reverses each COLUMN instead of each row — a perfect rotation, "
           "but counter-clockwise.",
   "java": """class Solution {
    public void rotate(int[][] matrix) {
        int n = matrix.length;
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++) {
                int t = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = t;
            }
        for (int top = 0, bot = n - 1; top < bot; top++, bot--) {
            int[] t = matrix[top];
            matrix[top] = matrix[bot];
            matrix[bot] = t;
        }
    }
}""",
 },
}

M_SPIRAL = {
 "id": "spiral-matrix",
 "limits": {"matrix.length": [1, 10], "matrix[i]": [-100, 100]},
 "story": {
   "title": "The Spiral Scan",
   "brief": "<p>To read a whole patch of the fold's surface, the probe flies a spiral: along "
            "the top edge, down the right side, back along the bottom, up the left, and "
            "inward ring by ring until it has passed over every cell once.</p>"
            "<p>Given the <code>m x n</code> grid of readings, return them in the order the "
            "probe collects them.</p>",
   "directive": "Return all elements of the matrix in spiral order.",
   "reward": "The spiral finishes in the middle of the patch, over the one cell whose reading "
             "is exactly zero — not low, zero. Space ends there."
 },
 "spec": {
   "statement": "<p>Given an <code>m x n</code> <code>matrix</code>, return <em>all elements "
                "of the</em> <code>matrix</code> <em>in spiral order</em>.</p>",
   "examples": [
     {"input": "matrix = [[1,2,3],[4,5,6],[7,8,9]]", "output": "[1,2,3,6,9,8,7,4,5]", "explain": None},
     {"input": "matrix = [[1,2,3,4],[5,6,7,8],[9,10,11,12]]", "output": "[1,2,3,4,8,12,11,10,9,5,6,7]",
      "explain": None},
   ],
   "constraints": ["m == matrix.length", "n == matrix[i].length", "1 <= m, n <= 10",
                   "-100 <= matrix[i][j] <= 100"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<Integer> spiralOrder(int[][] matrix) {\n        \n    }\n}",
   "python": "class Solution:\n    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "spiralOrder", "args": ["matrix"], "arg_types": {"matrix": "int[][]"},
           "compare": "exact"},
 "tests": [t({"matrix": m}, spiral(m), vis) for m, vis in [
     (ROT_EX1, True), ([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], True),
     ([[1]], False), ([[1, 2, 3]], False), ([[1], [2], [3]], False), ([[1, 2], [3, 4], [5, 6]], False),
     ([[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]], False), ([[7], [9], [6]], False),
     *[(rmat(R, C, -100, 100), False) for R, C in ((4, 4), (3, 7), (7, 3), (5, 6), (10, 10), (9, 1), (1, 10), (10, 9))]]],
 "hints": [
   "Keep four boundaries: top, bottom, left, right. Walk the top row left to right, then "
   "the right column downward, then the bottom row right to left, then the left column "
   "upward — and shrink each boundary after using it.",
   "The trap is the last ring when it is a single row or a single column: after walking "
   "the top row and right column, there may be no separate bottom row (or left column) "
   "left, and walking it anyway repeats elements.",
   "while top <= bottom and left <= right: top row; right column (top+1..bottom); if top < "
   "bottom: bottom row backwards; if left < right: left column upwards; then top++, "
   "bottom--, left++, right--. O(m · n) time, O(1) extra space.",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(1) beyond the output"},
 "viz": "geometry", "viz_input": {"mode": "spiral", "matrix": [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<Integer> spiralOrder(int[][] matrix) {
        List<Integer> out = new ArrayList<>();
        int top = 0, bot = matrix.length - 1, left = 0, right = matrix[0].length - 1;
        while (top <= bot && left <= right) {
            for (int c = left; c <= right; c++) out.add(matrix[top][c]);
            for (int r = top + 1; r <= bot; r++) out.add(matrix[r][right]);
            if (top < bot) for (int c = right - 1; c >= left; c--) out.add(matrix[bot][c]);
            if (left < right) for (int r = bot - 1; r > top; r--) out.add(matrix[r][left]);
            top++; bot--; left++; right--;
        }
        return out;
    }
}""",
   "python": """class Solution:
    def spiralOrder(self, matrix):
        out = []
        while matrix:
            out += matrix.pop(0)
            matrix = [list(r) for r in zip(*matrix)][::-1]
        return out""",
 },
 "wrong": {
   "note": "Walks all four sides of every ring without checking whether the last ring is a "
           "single row or column, so those elements are collected twice.",
   "java": """import java.util.*;

class Solution {
    public List<Integer> spiralOrder(int[][] matrix) {
        List<Integer> out = new ArrayList<>();
        int top = 0, bot = matrix.length - 1, left = 0, right = matrix[0].length - 1;
        while (top <= bot && left <= right) {
            for (int c = left; c <= right; c++) out.add(matrix[top][c]);
            for (int r = top + 1; r <= bot; r++) out.add(matrix[r][right]);
            for (int c = right - 1; c >= left; c--) out.add(matrix[bot][c]);
            for (int r = bot - 1; r > top; r--) out.add(matrix[r][left]);
            top++; bot--; left++; right--;
        }
        return out;
    }
}""",
 },
}

SZ_EX2 = [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]

M_ZEROES = {
 "id": "set-matrix-zeroes",
 "limits": {"matrix.length": [1, 200], "matrix[i]": [-2147483648, 2147483647]},
 "story": {
   "title": "Dead Lines",
   "brief": "<p>The probe's sensor array is a grid of detectors. When a detector reads "
            "exactly zero it has touched the flat region, and its whole row and its whole "
            "column of readings can no longer be trusted — they must be zeroed out before "
            "the image is analysed.</p>"
            "<p>Do it <em>in place</em>: every row and column that contained an original "
            "zero becomes all zeros. Zeros you write must not trigger more zeroing.</p>",
   "directive": "Set every row and column containing a 0 to all 0s, in place.",
   "reward": "Three rows and two columns go dark. The rest of the image is clean, and it "
             "shows the fold's edge sliding forward a few hundred kilometres a day."
 },
 "spec": {
   "statement": "<p>Given an <code>m x n</code> integer matrix <code>matrix</code>, if an "
                "element is <code>0</code>, set its entire row and column to "
                "<code>0</code>'s.</p>"
                "<p>You must do it <strong>in place</strong>.</p>",
   "examples": [
     {"input": "matrix = [[1,1,1],[1,0,1],[1,1,1]]", "output": "[[1,0,1],[0,0,0],[1,0,1]]", "explain": None},
     {"input": "matrix = [[0,1,2,0],[3,4,5,2],[1,3,1,5]]", "output": "[[0,0,0,0],[0,4,5,0],[0,3,1,0]]",
      "explain": None},
   ],
   "constraints": ["m == matrix.length", "n == matrix[0].length", "1 <= m, n <= 200",
                   "-2^31 <= matrix[i][j] <= 2^31 - 1"],
 },
 "starters": {
   "java": "class Solution {\n    public void setZeroes(int[][] matrix) {\n        \n    }\n}",
   "python": "class Solution:\n    def setZeroes(self, matrix: List[List[int]]) -> None:\n"
             "        \"\"\"\n        Do not return anything, modify matrix in-place instead.\n        \"\"\"\n        pass",
 },
 "judge": {"kind": "inplace", "entry": "setZeroes", "args": ["matrix"], "inplace_arg": 0,
           "arg_types": {"matrix": "int[][]"}, "compare": "exact"},
 "tests": [t({"matrix": m}, set_zeroes(m), vis) for m, vis in [
     ([[1, 1, 1], [1, 0, 1], [1, 1, 1]], True), (SZ_EX2, True), ([[0]], False), ([[1]], False),
     ([[1, 0]], False), ([[1], [0]], False), ([[1, 2, 3], [4, 0, 6], [7, 8, 0]], False),
     ([[-2147483648, 2147483647], [0, 5]], False),
     *[(zero_mat(R, C, p), False) for R, C, p in ((5, 5, 0.1), (8, 12, 0.05), (30, 30, 0.01))],
     (zero_mat(200, 200, 0.0005), False), (zero_mat(200, 150, 0.0), False),
     (zero_mat(200, 200, 0.00005), False)]],
 "hints": [
   "Zeroing a row and column the moment you find a 0 is a trap: the zeros you just wrote "
   "look like original zeros to the rest of the scan, and the whole matrix collapses.",
   "First RECORD which rows and columns contain a zero (two boolean arrays, O(m + n) "
   "space), then do a second pass that zeroes every cell whose row or column was "
   "recorded.",
   "O(1) space: use the first row and first column as the record. Remember separately "
   "whether the first row itself (and first column) had a zero, mark matrix[i][0] = "
   "matrix[0][j] = 0 for each zero, zero the inner cells from the marks, then handle the "
   "first row and column last. O(m · n) time.",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(1)"},
 "viz": "geometry", "viz_input": {"mode": "zeroes", "matrix": [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5], [6, 0, 7, 8]]},
 "reference": {
   "java": """class Solution {
    public void setZeroes(int[][] matrix) {
        int m = matrix.length, n = matrix[0].length;
        boolean firstRow = false, firstCol = false;
        for (int j = 0; j < n; j++) if (matrix[0][j] == 0) firstRow = true;
        for (int i = 0; i < m; i++) if (matrix[i][0] == 0) firstCol = true;
        for (int i = 1; i < m; i++)
            for (int j = 1; j < n; j++)
                if (matrix[i][j] == 0) { matrix[i][0] = 0; matrix[0][j] = 0; }
        for (int i = 1; i < m; i++)
            for (int j = 1; j < n; j++)
                if (matrix[i][0] == 0 || matrix[0][j] == 0) matrix[i][j] = 0;
        if (firstRow) for (int j = 0; j < n; j++) matrix[0][j] = 0;
        if (firstCol) for (int i = 0; i < m; i++) matrix[i][0] = 0;
    }
}""",
   "python": """class Solution:
    def setZeroes(self, matrix):
        rows = {i for i, r in enumerate(matrix) for v in r if v == 0}
        cols = {j for r in matrix for j, v in enumerate(r) if v == 0}
        for i, r in enumerate(matrix):
            for j in range(len(r)):
                if i in rows or j in cols:
                    r[j] = 0""",
 },
 "wrong": {
   "note": "Zeroes the row and column the moment it meets a 0, so the zeros it writes are "
           "mistaken for original ones and spread across the matrix.",
   "java": """class Solution {
    public void setZeroes(int[][] matrix) {
        int m = matrix.length, n = matrix[0].length;
        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                if (matrix[i][j] == 0) {
                    for (int k = 0; k < n; k++) matrix[i][k] = 0;
                    for (int k = 0; k < m; k++) matrix[k][j] = 0;
                }
    }
}""",
 },
}

M_HAPPY = {
 "id": "happy-number",
 "limits": {"n": [1, 2147483647]},
 "story": {
   "title": "The Settling Signal",
   "brief": "<p>The probe's navigation computer has a crude self-test: take its status code, "
            "replace it with the sum of the squares of its digits, and repeat. A healthy "
            "code settles at exactly <code>1</code>; a faulty one never does, cycling "
            "forever through the same values.</p>"
            "<p>Given a status code <code>n</code>, decide whether it settles at 1.</p>",
   "directive": "Return true if n is a happy number.",
   "reward": "Healthy — after six steps. The engineers frame the printout: a seven-digit code "
             "that walked down to 7, then 49, then up again, before finally reaching 1."
 },
 "spec": {
   "statement": "<p>Write an algorithm to determine if a number <code>n</code> is happy.</p>"
                "<p>A <strong>happy number</strong> is a number defined by the following "
                "process:</p>"
                "<ul><li>Starting with any positive integer, replace the number by the sum of "
                "the squares of its digits.</li>"
                "<li>Repeat the process until the number equals 1 (where it will stay), or it "
                "<strong>loops endlessly in a cycle</strong> which does not include 1.</li>"
                "<li>Those numbers for which this process <strong>ends in 1</strong> are "
                "happy.</li></ul>"
                "<p>Return <code>true</code> <em>if</em> <code>n</code> <em>is a happy number, "
                "and</em> <code>false</code> <em>if not</em>.</p>",
   "examples": [
     {"input": "n = 19", "output": "true",
      "explain": "1² + 9² = 82, 8² + 2² = 68, 6² + 8² = 100, 1² + 0² + 0² = 1."},
     {"input": "n = 2", "output": "false", "explain": None},
   ],
   "constraints": ["1 <= n <= 2^31 - 1"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean isHappy(int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def isHappy(self, n: int) -> bool:\n        pass",
 },
 "judge": {"kind": "function", "entry": "isHappy", "args": ["n"], "arg_types": {"n": "int"}, "compare": "exact"},
 "tests": [t({"n": n}, happy(n), vis) for n, vis in [
     (19, True), (2, True), (1, False), (7, False), (4, False), (10, False), (100, False), (1111111, False),
     (1121, False), (2147483647, False), (1999999999, False), (989, False), (3, False), (28, False),
     *[(rng.randint(1, INT_MAX), False) for _ in range(6)]]],
 "hints": [
   "The sequence either reaches 1 or repeats a value — the digit-square sum of a big number "
   "is small (at most 810 for a 10-digit number), so the values cannot grow forever. The "
   "question is how to notice a repeat.",
   "Keep a set of the values seen so far: if the next value is already in it, you are in a "
   "cycle that does not include 1. Do not stop early at single digits — 7 is happy "
   "(7 -> 49 -> 97 -> 130 -> 10 -> 1).",
   "Or use Floyd's tortoise and hare: slow = next(n), fast = next(next(n)) each step; stop "
   "when they meet or fast reaches 1. O(log n) per step, O(1) space.",
 ],
 "complexity": {"time": "O(log n)", "space": "O(1) with Floyd"},
 "viz": "geometry", "viz_input": {"mode": "happy", "n": 7},
 "reference": {
   "java": """class Solution {
    public boolean isHappy(int n) {
        int slow = n, fast = next(n);
        while (fast != 1 && slow != fast) {
            slow = next(slow);
            fast = next(next(fast));
        }
        return fast == 1;
    }

    private int next(int n) {
        int s = 0;
        while (n > 0) {
            int d = n % 10;
            s += d * d;
            n /= 10;
        }
        return s;
    }
}""",
   "python": """class Solution:
    def isHappy(self, n):
        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            n = sum(int(d) ** 2 for d in str(n))
        return n == 1""",
 },
 "wrong": {
   "note": "Stops as soon as the value has one digit and answers \"is it 1?\" — but 7 is "
           "happy: 7 -> 49 -> 97 -> 130 -> 10 -> 1.",
   "java": """class Solution {
    public boolean isHappy(int n) {
        while (n >= 10) {
            int s = 0;
            for (int m = n; m > 0; m /= 10) s += (m % 10) * (m % 10);
            n = s;
        }
        return n == 1;
    }
}""",
 },
}

M_PLUSONE = {
 "id": "plus-one",
 "limits": {"digits.length": [1, 100], "digits[i]": [0, 9]},
 "story": {
   "title": "The Last Counter",
   "brief": "<p>The colony's day counter is kept as an array of decimal digits, most "
            "significant first — the old hardware stores numbers far longer than any machine "
            "word. Every midnight, one is added.</p>"
            "<p>Given the counter's digits, return the digits of the counter plus one. There "
            "are no leading zeros, except for the number 0 itself.</p>",
   "directive": "Return the digits of the number plus one.",
   "reward": "The counter rolls over from all nines to a one and a row of zeros. Somebody "
             "cheers; it has been a long time since anything on the moon grew a digit."
 },
 "spec": {
   "statement": "<p>You are given a <strong>large integer</strong> represented as an integer "
                "array <code>digits</code>, where each <code>digits[i]</code> is the "
                "<code>i<sup>th</sup></code> digit of the integer. The digits are ordered from "
                "most significant to least significant in left-to-right order. The large "
                "integer does not contain any leading <code>0</code>'s.</p>"
                "<p>Increment the large integer by one and return <em>the resulting array of "
                "digits</em>.</p>",
   "examples": [
     {"input": "digits = [1,2,3]", "output": "[1,2,4]",
      "explain": "The array represents the integer 123. Incrementing by one gives 124."},
     {"input": "digits = [4,3,2,1]", "output": "[4,3,2,2]", "explain": None},
     {"input": "digits = [9]", "output": "[1,0]",
      "explain": "The array represents the integer 9. Incrementing by one gives 10."},
   ],
   "constraints": ["1 <= digits.length <= 100", "0 <= digits[i] <= 9",
                   "digits does not contain any leading 0's."],
 },
 "starters": {
   "java": "class Solution {\n    public int[] plusOne(int[] digits) {\n        \n    }\n}",
   "python": "class Solution:\n    def plusOne(self, digits: List[int]) -> List[int]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "plusOne", "args": ["digits"], "arg_types": {"digits": "int[]"},
           "compare": "exact"},
 "tests": [t({"digits": d}, plus_one(d), vis) for d, vis in [
     ([1, 2, 3], True), ([4, 3, 2, 1], True), ([9], True), ([9, 9, 9], False), ([0], False),
     ([1, 9, 9], False), ([8, 9, 9, 9], False), ([9] * 18, False), ([9] * 19, False),
     ([1] + [0] * 19, False),
     *[([rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(n - 1)], False) for n in (5, 30, 100)],
     ([9] * 100, False), ([rng.randint(1, 9)] + [9] * 99, False)]],
 "hints": [
   "Converting the digits to a number, adding one and converting back fails here: a "
   "100-digit number does not fit in a long (which tops out around 9.2 × 10^18).",
   "Add one the way you would on paper, from the last digit: a digit below 9 just "
   "increments and you are done; a 9 becomes 0 and the carry moves left.",
   "for i from the end: if digits[i] < 9: digits[i]++; return digits. Else digits[i] = 0. "
   "If the loop finishes, every digit was 9: return [1] followed by all the zeros. O(n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(1) (O(n) only when the length grows)"},
 "viz": "geometry", "viz_input": {"mode": "plusone", "digits": [1, 9, 9, 9]},
 "reference": {
   "java": """class Solution {
    public int[] plusOne(int[] digits) {
        for (int i = digits.length - 1; i >= 0; i--) {
            if (digits[i] < 9) {
                digits[i]++;
                return digits;
            }
            digits[i] = 0;
        }
        int[] out = new int[digits.length + 1];
        out[0] = 1;
        return out;
    }
}""",
   "python": """class Solution:
    def plusOne(self, digits):
        for i in range(len(digits) - 1, -1, -1):
            if digits[i] < 9:
                digits[i] += 1
                return digits
            digits[i] = 0
        return [1] + digits""",
 },
 "wrong": {
   "note": "Builds the number in a long, adds one and splits it back into digits — fine for "
           "short counters, silently wrong once the number passes 2^63.",
   "java": """import java.util.*;

class Solution {
    public int[] plusOne(int[] digits) {
        long value = 0;
        for (int d : digits) value = value * 10 + d;
        value++;
        String s = Long.toString(value);
        int[] out = new int[s.length()];
        for (int i = 0; i < s.length(); i++) out[i] = s.charAt(i) - '0';
        return out;
    }
}""",
 },
}


def pow_case(x, n):
    v = x ** n
    assert abs(v) <= 10**4 + 1e-9, (x, n, v)
    return x, n


POW_CASES = [((2.0, 10), True), ((2.1, 3), True), ((2.0, -2), True), ((2.0, -2147483648), False),
             ((1.0, 2147483647), False), ((-1.0, -2147483648), False), ((-1.0, 2147483647), False),
             ((0.00001, 2147483647), False), ((1.00001, 123456), False), ((0.99999, 948688), False),
             ((-2.0, 13), False), ((34.00515, -3), False), ((8.84372, -5), False), ((0.44528, 0), False),
             ((-0.5, 7), False), ((99.99999, 2), False), ((1.0000001, 9999999), False),
             ((-1.0000001, 9999999), False), ((0.9999999, 2147483647), False),
             ((-2.0, -2147483648), False), ((3.0, -2147483648), False)]

M_POW = {
 "id": "powx-n",
 "limits": {"x": [-99.99999, 99.99999], "n": [-2147483648, 2147483647]},
 "story": {
   "title": "Compounding",
   "brief": "<p>The fold advances by a fixed factor every hour, and the astronomers need "
            "that factor raised to enormous powers — hours stretching into decades, and "
            "sometimes backwards in time, which means negative powers.</p>"
            "<p>Implement <code>pow(x, n)</code>: <code>x</code> raised to the integer power "
            "<code>n</code>. <code>n</code> can be anywhere in the 32-bit range, so "
            "multiplying <code>x</code> by itself <code>n</code> times would take a billion "
            "steps.</p>",
   "directive": "Return x raised to the power n.",
   "reward": "The answer comes back instantly for a power of two billion: about eleven years "
             "until the edge reaches the inner moon. Long enough to do something."
 },
 "spec": {
   "statement": "<p>Implement <code>pow(x, n)</code>, which calculates <code>x</code> raised "
                "to the power <code>n</code> (i.e., <code>x<sup>n</sup></code>).</p>"
                "<p>Answers within <code>10<sup>-5</sup></code> of the true value are "
                "accepted.</p>",
   "examples": [
     {"input": "x = 2.00000, n = 10", "output": "1024.00000", "explain": None},
     {"input": "x = 2.10000, n = 3", "output": "9.26100", "explain": None},
     {"input": "x = 2.00000, n = -2", "output": "0.25000", "explain": "2^-2 = 1/2^2 = 1/4 = 0.25"},
   ],
   "constraints": ["-100.0 < x < 100.0", "-2^31 <= n <= 2^31 - 1", "n is an integer.",
                   "Either x is not zero or n > 0.", "-10^4 <= x^n <= 10^4"],
 },
 "starters": {
   "java": "class Solution {\n    public double myPow(double x, int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def myPow(self, x: float, n: int) -> float:\n        pass",
 },
 "judge": {"kind": "function", "entry": "myPow", "args": ["x", "n"], "arg_types": {"x": "double", "n": "int"},
           "compare": "float_tol", "timeout": {"java": 12, "python": 30},
           "time_limit_ms": {"java": 100, "python": 1000}},
 "tests": [t({"x": x, "n": n}, x ** n, vis) for (x, n), vis in [(pow_case(*c), v) for c, v in POW_CASES]],
 "hints": [
   "Multiplying n times is O(n) — two billion steps for the largest n. But x^n = "
   "(x^(n/2))² when n is even, and x · (x^(n/2))² when it is odd: halving n each time takes "
   "only about 31 steps.",
   "For a negative n, compute (1/x)^(-n). Careful: -n overflows when n = -2^31 (there is no "
   "+2^31 in a 32-bit int). Copy n into a long before negating.",
   "Iteratively: long e = n; if e < 0: x = 1/x, e = -e. result = 1; while e > 0: if e is "
   "odd, result *= x; x *= x; e >>= 1. O(log |n|) time, O(1) space.",
 ],
 "complexity": {"time": "O(log |n|)", "space": "O(1)"},
 "viz": "geometry", "viz_input": {"mode": "pow", "x": 2, "n": 13},
 "reference": {
   "java": """class Solution {
    public double myPow(double x, int n) {
        long e = n;
        if (e < 0) {
            x = 1 / x;
            e = -e;
        }
        double result = 1.0;
        while (e > 0) {
            if ((e & 1) == 1) result *= x;
            x *= x;
            e >>= 1;
        }
        return result;
    }
}""",
   "python": """class Solution:
    def myPow(self, x, n):
        def helper(x, n):
            if n == 0:
                return 1.0
            half = helper(x * x, n // 2)
            return half * x if n % 2 else half

        res = helper(x, abs(n))
        return res if n >= 0 else 1 / res""",
 },
 "wrong": {
   "note": "Negates n in an int: for n = -2^31 the negation overflows back to -2^31, the "
           "loop never runs, and 2^-2147483648 comes out as 1.0 instead of 0.",
   "java": """class Solution {
    public double myPow(double x, int n) {
        if (n < 0) {
            x = 1 / x;
            n = -n;
        }
        double result = 1.0;
        while (n > 0) {
            if ((n & 1) == 1) result *= x;
            x *= x;
            n >>= 1;
        }
        return result;
    }
}""",
 },
 "slow": {
   "note": "Correct, but multiplies by x once per unit of |n| — two billion multiplications "
           "for the largest powers.",
   "java": """class Solution {
    public double myPow(double x, int n) {
        long e = n;
        if (e < 0) {
            x = 1 / x;
            e = -e;
        }
        double result = 1.0;
        for (long i = 0; i < e; i++) {
            result *= x;
            if (result == 0.0) break;
        }
        return result;
    }
}""",
 },
}

M_MULTIPLY = {
 "id": "multiply-strings",
 "limits": {"num1.length": [1, 200], "num2.length": [1, 200]},
 "story": {
   "title": "Long Multiplication",
   "brief": "<p>The fold's growth predictions run on numbers hundreds of digits long, and the "
            "moon's old computers have no big-number library — only strings of decimal "
            "digits.</p>"
            "<p>Multiply two non-negative integers given as strings and return the product "
            "as a string, without converting either input to a built-in integer type (and "
            "without BigInteger).</p>",
   "directive": "Return the product of num1 and num2 as a string.",
   "reward": "Three hundred and ninety-nine digits, every one of them checked by hand on the "
             "night shift. The prediction holds."
 },
 "spec": {
   "statement": "<p>Given two non-negative integers <code>num1</code> and <code>num2</code> "
                "represented as strings, return the product of <code>num1</code> and "
                "<code>num2</code>, also represented as a string.</p>"
                "<p><strong>Note:</strong> You must not use any built-in BigInteger library or "
                "convert the inputs to integer directly.</p>",
   "examples": [
     {"input": 'num1 = "2", num2 = "3"', "output": '"6"', "explain": None},
     {"input": 'num1 = "123", num2 = "456"', "output": '"56088"', "explain": None},
   ],
   "constraints": ["1 <= num1.length, num2.length <= 200", "num1 and num2 consist of digits only.",
                   "Both num1 and num2 do not contain any leading zero, except the number 0 itself."],
 },
 "starters": {
   "java": "class Solution {\n    public String multiply(String num1, String num2) {\n        \n    }\n}",
   "python": "class Solution:\n    def multiply(self, num1: str, num2: str) -> str:\n        pass",
 },
 "judge": {"kind": "function", "entry": "multiply", "args": ["num1", "num2"],
           "arg_types": {"num1": "string", "num2": "string"}, "compare": "exact"},
 "tests": [t({"num1": a, "num2": b}, multiply(a, b), vis) for (a, b), vis in [
     (("2", "3"), True), (("123", "456"), True), (("0", "52"), False), (("52", "0"), False),
     (("0", "0"), False), (("9", "99"), False), (("999", "999"), False), (("1", "1"), False),
     (("10", "100"), False), (("9133", "0"), False),
     *[((str(rng.randint(1, 10**k)), str(rng.randint(1, 10**m))), False) for k, m in ((5, 7), (30, 20), (199, 199))],
     (("9" * 200, "9" * 200), False), (("1" + "0" * 199, "1" + "0" * 199), False)]],
 "hints": [
   "Do what you would do on paper, but collect every partial product into one result "
   "array: digit i of num1 times digit j of num2 lands in positions i + j and i + j + 1 of "
   "the product (counting from the left, with len1 + len2 positions in total).",
   "Go from the rightmost digits leftwards: add num1[i] · num2[j] to res[i + j + 1], keep "
   "the last digit there and push the carry into res[i + j].",
   "Finally skip leading zeros — if nothing is left, the answer is \"0\" (anything times 0 "
   "must not come out as \"000\"). O(len1 · len2) time.",
 ],
 "complexity": {"time": "O(m · n)", "space": "O(m + n)"},
 "viz": "geometry", "viz_input": {"mode": "multiply", "a": "123", "b": "45"},
 "reference": {
   "java": """class Solution {
    public String multiply(String num1, String num2) {
        int[] res = new int[num1.length() + num2.length()];
        for (int i = num1.length() - 1; i >= 0; i--)
            for (int j = num2.length() - 1; j >= 0; j--) {
                int p = (num1.charAt(i) - '0') * (num2.charAt(j) - '0') + res[i + j + 1];
                res[i + j + 1] = p % 10;
                res[i + j] += p / 10;
            }
        StringBuilder sb = new StringBuilder();
        for (int d : res) if (sb.length() > 0 || d != 0) sb.append(d);
        return sb.length() == 0 ? "0" : sb.toString();
    }
}""",
   "python": """class Solution:
    def multiply(self, num1, num2):
        if "0" in (num1, num2):
            return "0"
        res = [0] * (len(num1) + len(num2))
        a, b = num1[::-1], num2[::-1]
        for i in range(len(a)):
            for j in range(len(b)):
                d = int(a[i]) * int(b[j])
                res[i + j] += d
                res[i + j + 1] += res[i + j] // 10
                res[i + j] %= 10
        res = res[::-1]
        k = 0
        while k < len(res) and res[k] == 0:
            k += 1
        return "".join(map(str, res[k:]))""",
 },
 "wrong": {
   "note": "Strips only ONE leading zero, so a product with zero as a factor comes out as "
           "\"00\" or longer instead of \"0\".",
   "java": """class Solution {
    public String multiply(String num1, String num2) {
        int[] res = new int[num1.length() + num2.length()];
        for (int i = num1.length() - 1; i >= 0; i--)
            for (int j = num2.length() - 1; j >= 0; j--) {
                int p = (num1.charAt(i) - '0') * (num2.charAt(j) - '0') + res[i + j + 1];
                res[i + j + 1] = p % 10;
                res[i + j] += p / 10;
            }
        StringBuilder sb = new StringBuilder();
        for (int d : res) sb.append(d);
        return sb.charAt(0) == '0' ? sb.substring(1) : sb.toString();
    }
}""",
 },
}

DS_EX = (["DetectSquares", "add", "add", "add", "count", "count", "add", "count"],
         [[], [[3, 10]], [[11, 2]], [[3, 2]], [[11, 10]], [[14, 8]], [[11, 2]], [[11, 10]]])


def ds_case(ops_args, vis=False):
    ops, args = ops_args
    out = {"ops": ops, "args": args, "out": squares_sim(ops, args)}
    if vis:
        out["visible"] = True
    return out


M_SQUARES = {
 "id": "detect-squares",
 "limits": {},
 "story": {
   "title": "Survey Markers",
   "brief": "<p>Surveyors on the inner moon drop beacons as they map the ground ahead of the "
            "fold. Each beacon sits at an integer point <code>[x, y]</code>; several can sit "
            "on the same point.</p>"
            "<p>Build the tracker. <code>add(point)</code> records a beacon. "
            "<code>count(point)</code> returns how many ways a query point and three "
            "recorded beacons can form an axis-aligned square with <em>positive</em> area — "
            "beacons on the same point count separately.</p>",
   "directive": "Implement DetectSquares with add and count.",
   "reward": "Two squares through the test beacon; dozens on the real survey grid. Each one "
             "is a patch of ground that will still be ground in eleven years."
 },
 "spec": {
   "statement": "<p>You are given a stream of points on the X-Y plane. Design an algorithm "
                "that:</p>"
                "<ul><li><strong>Adds</strong> new points from the stream into a data "
                "structure. <strong>Duplicate</strong> points are allowed and should be "
                "treated as different points.</li>"
                "<li>Given a query point, <strong>counts</strong> the number of ways to choose "
                "three points from the data structure such that the three points and the "
                "query point form an <strong>axis-aligned square</strong> with "
                "<strong>positive area</strong>.</li></ul>"
                "<p>Implement the <code>DetectSquares</code> class:</p>"
                "<ul><li><code>DetectSquares()</code> Initializes the object with an empty "
                "data structure.</li>"
                "<li><code>void add(int[] point)</code> Adds a new point <code>point = [x, "
                "y]</code> to the data structure.</li>"
                "<li><code>int count(int[] point)</code> Counts the number of ways to form "
                "axis-aligned squares with point <code>point = [x, y]</code> as described "
                "above.</li></ul>",
   "examples": [
     {"input": '["DetectSquares","add","add","add","count","count","add","count"]\n'
               "[[],[[3,10]],[[11,2]],[[3,2]],[[11,10]],[[14,8]],[[11,2]],[[11,10]]]",
      "output": "[null,null,null,null,1,0,null,2]",
      "explain": "count([11,10]) finds the square with [3,10], [11,2], [3,2]. count([14,8]) "
                 "finds none. After a second [11,2] is added, count([11,10]) finds two "
                 "squares — one for each copy of [11,2]."},
   ],
   "constraints": ["point.length == 2", "0 <= x, y <= 1000",
                   "At most 3000 calls in total will be made to add and count."],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass DetectSquares {\n\n    public DetectSquares() {\n        \n    }\n\n"
           "    public void add(int[] point) {\n        \n    }\n\n    public int count(int[] point) {\n        \n    }\n}",
   "python": "class DetectSquares:\n\n    def __init__(self):\n        pass\n\n"
             "    def add(self, point: List[int]) -> None:\n        pass\n\n"
             "    def count(self, point: List[int]) -> int:\n        pass",
 },
 "judge": {"kind": "design", "design_class": "DetectSquares", "void_ops": ["add"], "compare": "exact",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 300, "python": 5000}},
 "tests": [
   ds_case(DS_EX, True),
   ds_case((["DetectSquares", "add", "count"], [[], [[1, 1]], [[1, 1]]])),
   ds_case((["DetectSquares", "add", "add", "add", "add", "count"], [[], [[0, 0]], [[0, 0]], [[1, 0]], [[0, 1]], [[1, 1]]])),
   ds_case((["DetectSquares", "add", "add", "add", "count", "add", "count"],
            [[], [[5, 5]], [[5, 5]], [[5, 5]], [[5, 5]], [[6, 6]], [[5, 5]]])),
   ds_case((["DetectSquares", "add", "add", "add", "count", "count", "count", "count"],
            [[], [[0, 0]], [[0, 2]], [[2, 0]], [[2, 2]], [[2, 1]], [[-0, 0]], [[1000, 1000]]])),
   *[ds_case(squares_ops(n, hi, 0.6)) for n, hi in ((20, 3), (60, 5), (200, 8), (400, 20))],
   ds_case(squares_ops(3000, 30, 0.5)), ds_case(squares_ops(3000, 1000, 0.7)),
   ds_case(squares_bulk(1500, 1499, 40)),
 ],
 "hints": [
   "Pick the point DIAGONALLY opposite the query in the square: it fixes the side length and "
   "the other two corners. A square has positive area only if that diagonal point differs "
   "in both x and y by the same non-zero amount.",
   "Store a count for every distinct point (a hash map from (x, y) to its multiplicity). For "
   "each stored point (px, py) with |px - qx| == |py - qy| != 0, the squares it closes "
   "number count(px, py) · count(px, qy) · count(qx, py).",
   "add: increment the point's count (and keep a list of distinct points). count: loop over "
   "distinct points as the diagonal and sum the products. O(1) add, O(n) count — instead "
   "of trying every pair of stored points. (In Python, do not call the dictionary "
   "self.count: it would hide the count() method.)",
 ],
 "complexity": {"time": "add O(1), count O(n)", "space": "O(n)"},
 "viz": "geometry", "viz_input": {"mode": "squares", "points": [[3, 10], [11, 2], [3, 2], [11, 2], [6, 5], [11, 5], [6, 10]],
                                  "query": [11, 10]},
 "reference": {
   "java": """import java.util.*;

class DetectSquares {
    private final Map<Long, Integer> count = new HashMap<>();
    private final List<int[]> distinct = new ArrayList<>();

    private static long key(int x, int y) {
        return (long) x * 2001 + y;
    }

    public DetectSquares() {
    }

    public void add(int[] point) {
        long k = key(point[0], point[1]);
        if (count.merge(k, 1, Integer::sum) == 1) distinct.add(new int[]{point[0], point[1]});
    }

    public int count(int[] point) {
        int qx = point[0], qy = point[1], total = 0;
        for (int[] p : distinct) {
            int px = p[0], py = p[1];
            if (Math.abs(px - qx) != Math.abs(py - qy) || px == qx) continue;
            total += count.get(key(px, py))
                   * count.getOrDefault(key(px, qy), 0)
                   * count.getOrDefault(key(qx, py), 0);
        }
        return total;
    }
}""",
   "python": """from collections import defaultdict


class DetectSquares:

    def __init__(self):
        self.pts = defaultdict(int)  # not self.count — that would shadow the count() method

    def add(self, point):
        self.pts[tuple(point)] += 1

    def count(self, point):
        qx, qy = point
        total = 0
        for (x, y), c in list(self.pts.items()):
            if abs(x - qx) != abs(y - qy) or x == qx:
                continue
            total += c * self.pts.get((x, qy), 0) * self.pts.get((qx, y), 0)
        return total""",
 },
 "wrong": {
   "note": "Forgets that the square needs positive area: a stored copy of the query point "
           "itself passes the |dx| == |dy| test with dx = dy = 0 and is counted.",
   "java": """import java.util.*;

class DetectSquares {
    private final Map<Long, Integer> count = new HashMap<>();
    private final List<int[]> distinct = new ArrayList<>();

    private static long key(int x, int y) {
        return (long) x * 2001 + y;
    }

    public DetectSquares() {
    }

    public void add(int[] point) {
        long k = key(point[0], point[1]);
        if (count.merge(k, 1, Integer::sum) == 1) distinct.add(new int[]{point[0], point[1]});
    }

    public int count(int[] point) {
        int qx = point[0], qy = point[1], total = 0;
        for (int[] p : distinct) {
            int px = p[0], py = p[1];
            if (Math.abs(px - qx) != Math.abs(py - qy)) continue;
            total += count.get(key(px, py))
                   * count.getOrDefault(key(px, qy), 0)
                   * count.getOrDefault(key(qx, py), 0);
        }
        return total;
    }
}""",
 },
 "slow": {
   "note": "Correct, but tries every pair of stored beacons as two of the corners on every "
           "count: O(n²) per query.",
   "java": """import java.util.*;

class DetectSquares {
    private final List<int[]> pts = new ArrayList<>();
    private final Map<Long, Integer> count = new HashMap<>();

    public DetectSquares() {
    }

    public void add(int[] point) {
        pts.add(new int[]{point[0], point[1]});
        count.merge((long) point[0] * 2001 + point[1], 1, Integer::sum);
    }

    public int count(int[] point) {
        int qx = point[0], qy = point[1], total = 0;
        for (int i = 0; i < pts.size(); i++)
            for (int j = 0; j < pts.size(); j++) {
                if (i == j) continue;
                int[] p = pts.get(i), q = pts.get(j);
                if (p[0] == qx && q[1] == qy && p[1] != qy && Math.abs(p[1] - qy) == Math.abs(q[0] - qx))
                    total += count.getOrDefault((long) q[0] * 2001 + p[1], 0);
            }
        return total;
    }
}""",
 },
}


MISSIONS = [M_ROTATE, M_SPIRAL, M_ZEROES, M_HAPPY, M_PLUSONE, M_POW, M_MULTIPLY, M_SQUARES]

CINEMATIC = {
 "codename": "TWO-DIMENSIONAL FOIL",
 "title": "End of Chapter Seventeen",
 "text": "Eleven years. That is the number the geometry gives them.\n\n"
         "The fold's edge is a straight line in an image that has been turned the right way "
         "up, scanned in a spiral to its zero point, cleaned of every dead detector, and "
         "projected forward by powers no one could compute by hand. Eleven years until the "
         "flat region reaches the inner moon.\n\n"
         "It is not enough time to run. It is enough time to say one last thing.\n\n"
         "The light-speed ship is long gone, and the broadcast through the star went out "
         "years ago. What remains is a single dish, a single laser, and the question of what "
         "to put into the smallest message that can still be called a message: everything "
         "they were, packed into the fewest bits that can survive the trip.\n\n"
         "Then they will send it. And then they will be done."
}

if __name__ == "__main__":
    apply(17, MISSIONS, cinematic=CINEMATIC)
