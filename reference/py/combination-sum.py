class Solution:
    def combinationSum(self, candidates, target):
        c = sorted(candidates)
        res, path = [], []

        def build(start, remaining):
            if remaining == 0:
                res.append(path[:])
                return
            for i in range(start, len(c)):
                if c[i] > remaining:
                    break
                path.append(c[i])
                build(i, remaining - c[i])
                path.pop()

        build(0, target)
        return res
