class Solution:
    def lengthOfLIS(self, nums):
        L = [1] * len(nums)
        for i in range(len(nums) - 1, -1, -1):
            for j in range(i + 1, len(nums)):
                if nums[i] < nums[j] and L[j] + 1 > L[i]:
                    L[i] = L[j] + 1
        return max(L)
