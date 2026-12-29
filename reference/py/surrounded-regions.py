class Solution:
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
                board[r][c] = "O" if board[r][c] == "S" else "X"
