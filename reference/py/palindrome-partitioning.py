class Solution:
    def partition(self, s):
        res, path = [], []

        def build(start):
            if start == len(s):
                res.append(path[:])
                return
            for end in range(start + 1, len(s) + 1):
                piece = s[start:end]
                if piece == piece[::-1]:
                    path.append(piece)
                    build(end)
                    path.pop()

        build(0)
        return res
