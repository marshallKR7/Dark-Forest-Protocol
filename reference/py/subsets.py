class Solution:
    def subsets(self, nums):
        res, path = [], []

        def build(start):
            res.append(path[:])
            for i in range(start, len(nums)):
                path.append(nums[i])
                build(i + 1)
                path.pop()

        build(0)
        return res
