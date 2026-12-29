class Solution:
    def insert(self, intervals, newInterval):
        out = []
        for i, (a, b) in enumerate(intervals):
            if newInterval[1] < a:
                out.append(newInterval)
                return out + intervals[i:]
            if b < newInterval[0]:
                out.append([a, b])
            else:
                newInterval = [min(a, newInterval[0]), max(b, newInterval[1])]
        out.append(newInterval)
        return out
