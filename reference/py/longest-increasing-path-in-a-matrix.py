class Solution:
    def longestIncreasingPath(self, matrix):
        R, C = len(matrix), len(matrix[0])
        best = [[1] * C for _ in range(R)]
        cells = sorted(((matrix[r][c], r, c) for r in range(R) for c in range(C)), reverse=True)
        for v, r, c in cells:
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < R and 0 <= nc < C and matrix[nr][nc] > v and best[nr][nc] + 1 > best[r][c]:
                    best[r][c] = best[nr][nc] + 1
        return max(max(row) for row in best)
