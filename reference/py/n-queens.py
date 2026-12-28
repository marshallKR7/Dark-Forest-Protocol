class Solution:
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
        return res
