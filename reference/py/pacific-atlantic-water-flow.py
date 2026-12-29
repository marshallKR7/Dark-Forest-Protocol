class Solution:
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
        return [[r, c] for r in range(R) for c in range(C) if (r, c) in pac and (r, c) in atl]
