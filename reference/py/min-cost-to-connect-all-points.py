class Solution:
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
        return total
