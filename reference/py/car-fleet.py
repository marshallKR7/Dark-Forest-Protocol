class Solution:
    def carFleet(self, target, position, speed):
        fleets, lead = 0, -1.0
        for p, s in sorted(zip(position, speed), reverse=True):
            t = (target - p) / s
            if t > lead:
                fleets += 1
                lead = t
        return fleets
