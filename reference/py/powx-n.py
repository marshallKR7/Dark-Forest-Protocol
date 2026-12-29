class Solution:
    def myPow(self, x, n):
        def helper(x, n):
            if n == 0:
                return 1.0
            half = helper(x * x, n // 2)
            return half * x if n % 2 else half

        res = helper(x, abs(n))
        return res if n >= 0 else 1 / res
