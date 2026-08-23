class Solution:
    def characterReplacement(self, s, k):
        count = [0] * 26
        lo = max_count = best = 0
        for hi, c in enumerate(s):
            count[ord(c) - 65] += 1
            max_count = max(max_count, count[ord(c) - 65])
            while (hi - lo + 1) - max_count > k:
                count[ord(s[lo]) - 65] -= 1
                lo += 1
            best = max(best, hi - lo + 1)
        return best
