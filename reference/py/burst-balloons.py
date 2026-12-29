class Solution:
    def maxCoins(self, nums):
        a = [1] + nums + [1]
        n = len(a)
        dp = [[0] * n for _ in range(n)]
        for gap in range(2, n):
            for lo in range(n - gap):
                hi = lo + gap
                ends = a[lo] * a[hi]
                row = dp[lo]
                best = 0
                for k in range(lo + 1, hi):
                    v = ends * a[k] + row[k] + dp[k][hi]
                    if v > best:
                        best = v
                row[hi] = best
        return dp[0][n - 1]
