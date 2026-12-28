class Solution:
    def permute(self, nums):
        res, path, used = [], [], [False] * len(nums)

        def build():
            if len(path) == len(nums):
                res.append(path[:])
                return
            for i in range(len(nums)):
                if used[i]:
                    continue
                used[i] = True
                path.append(nums[i])
                build()
                path.pop()
                used[i] = False

        build()
        return res
