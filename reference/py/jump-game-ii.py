class Solution:
    def jump(self, nums):
        res, l, r = 0, 0, 0
        while r < len(nums) - 1:
            far = max(i + nums[i] for i in range(l, r + 1))
            l, r = r + 1, far
            res += 1
        return res
