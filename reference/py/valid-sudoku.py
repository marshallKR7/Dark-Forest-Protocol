class Solution:
    def isValidSudoku(self, board):
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        blocks = [set() for _ in range(9)]
        for r, row in enumerate(board):
            for c, ch in enumerate(row):
                if ch == ".":
                    continue
                b = (r // 3) * 3 + (c // 3)
                if ch in rows[r] or ch in cols[c] or ch in blocks[b]:
                    return False
                rows[r].add(ch)
                cols[c].add(ch)
                blocks[b].add(ch)
        return True
