class Solution:
    def setZeroes(self, matrix):
        rows = {i for i, r in enumerate(matrix) for v in r if v == 0}
        cols = {j for r in matrix for j, v in enumerate(r) if v == 0}
        for i, r in enumerate(matrix):
            for j in range(len(r)):
                if i in rows or j in cols:
                    r[j] = 0
