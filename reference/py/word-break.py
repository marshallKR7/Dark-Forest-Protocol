class Solution:
    def wordBreak(self, s, wordDict):
        ok = [True] + [False] * len(s)
        for i in range(1, len(s) + 1):
            for w in wordDict:
                if len(w) <= i and ok[i - len(w)] and s.startswith(w, i - len(w)):
                    ok[i] = True
                    break
        return ok[len(s)]
