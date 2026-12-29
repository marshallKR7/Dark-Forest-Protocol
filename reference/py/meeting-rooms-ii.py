class Solution:
    def minMeetingRooms(self, intervals):
        starts = sorted(a for a, _ in intervals)
        ends = sorted(b for _, b in intervals)
        rooms = best = 0
        e = 0
        for s in starts:
            while ends[e] <= s:
                e += 1
                rooms -= 1
            rooms += 1
            best = max(best, rooms)
        return best
