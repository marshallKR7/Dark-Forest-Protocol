class Solution:
    def minWindow(self, s, t):
        if not t or len(s) < len(t):
            return ""
        need = {}
        for c in t:
            need[c] = need.get(c, 0) + 1
        missing = len(t)
        lo = 0
        best = (float("inf"), 0)
        for hi, c in enumerate(s):
            if need.get(c, 0) > 0:
                missing -= 1
            need[c] = need.get(c, 0) - 1
            while missing == 0:
                if hi - lo + 1 < best[0]:
                    best = (hi - lo + 1, lo)
                need[s[lo]] += 1
                if need[s[lo]] > 0:
                    missing += 1
                lo += 1
        return "" if best[0] == float("inf") else s[best[1]:best[1] + best[0]]
