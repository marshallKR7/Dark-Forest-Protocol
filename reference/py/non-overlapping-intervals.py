class Solution:
    def eraseOverlapIntervals(self, intervals):
        intervals = sorted(intervals)
        removed, prev_end = 0, intervals[0][1]
        for a, b in intervals[1:]:
            if a >= prev_end:
                prev_end = b
            else:
                removed += 1
                prev_end = min(prev_end, b)
        return removed
