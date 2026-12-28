class Solution:
    def subsetsWithDup(self, nums):
        a = sorted(nums)
        res, path = [], []

        def build(start):
            res.append(path[:])
            for i in range(start, len(a)):
                if i > start and a[i] == a[i - 1]:
                    continue
                path.append(a[i])
                build(i + 1)
                path.pop()

        build(0)
        return res
