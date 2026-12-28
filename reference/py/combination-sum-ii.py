class Solution:
    def combinationSum2(self, candidates, target):
        c = sorted(candidates)
        res, path = [], []

        def build(start, remaining):
            if remaining == 0:
                res.append(path[:])
                return
            for i in range(start, len(c)):
                if c[i] > remaining:
                    break
                if i > start and c[i] == c[i - 1]:
                    continue
                path.append(c[i])
                build(i + 1, remaining - c[i])
                path.pop()

        build(0, target)
        return res
