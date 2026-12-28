class Solution:
    KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
            "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

    def letterCombinations(self, digits):
        if not digits:
            return []
        res = []

        def build(i, cur):
            if i == len(digits):
                res.append(cur)
                return
            for ch in self.KEYS[digits[i]]:
                build(i + 1, cur + ch)

        build(0, "")
        return res
