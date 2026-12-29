class Solution:
    def merge(self, intervals):
        out = []
        for a, b in sorted(intervals, key=lambda iv: iv[0]):
            if out and a <= out[-1][1]:
                out[-1][1] = max(out[-1][1], b)
            else:
                out.append([a, b])
        return out
