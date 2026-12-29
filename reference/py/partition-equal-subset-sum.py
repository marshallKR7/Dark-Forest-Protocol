class Solution:
    def canPartition(self, nums):
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        reach = {0}
        for x in nums:
            reach |= {s + x for s in reach if s + x <= target}
            if target in reach:
                return True
        return target in reach
