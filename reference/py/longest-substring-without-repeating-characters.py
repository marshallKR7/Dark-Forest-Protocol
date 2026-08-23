class Solution:
    def lengthOfLongestSubstring(self, s):
        seen, lo, best = {}, 0, 0
        for hi, c in enumerate(s):
            if c in seen and seen[c] >= lo:
                lo = seen[c] + 1
            seen[c] = hi
            best = max(best, hi - lo + 1)
        return best
