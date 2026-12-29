class Solution:
    def findTargetSumWays(self, nums, target):
        ways = {0: 1}
        for x in nums:
            nxt = {}
            for s, w in ways.items():
                nxt[s + x] = nxt.get(s + x, 0) + w
                nxt[s - x] = nxt.get(s - x, 0) + w
            ways = nxt
        return ways.get(target, 0)
