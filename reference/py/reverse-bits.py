class Solution:
    def reverseBits(self, n):
        out = 0
        for i in range(32):
            out |= ((n >> i) & 1) << (31 - i)
        return out
