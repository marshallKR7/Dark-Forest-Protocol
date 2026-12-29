class Solution:
    def numDecodings(self, s):
        a, b = 1, (0 if s[0] == "0" else 1)
        for i in range(2, len(s) + 1):
            cur = 0 if s[i - 1] == "0" else b
            if 10 <= int(s[i - 2:i]) <= 26:
                cur += a
            a, b = b, cur
        return b
