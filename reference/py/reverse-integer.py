class Solution:
    def reverse(self, x):
        MAX = 2**31 - 1
        sign = -1 if x < 0 else 1
        x = abs(x)
        res = 0
        while x:
            d = x % 10
            x //= 10
            if res > (MAX - d) // 10:
                return 0
            res = res * 10 + d
        res *= sign
        return res if -2**31 <= res <= MAX else 0
