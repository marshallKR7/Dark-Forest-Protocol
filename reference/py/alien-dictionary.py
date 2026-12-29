class Solution:
    def alienOrder(self, words):
        after = {c: set() for w in words for c in w}
        for a, b in zip(words, words[1:]):
            n = min(len(a), len(b))
            if len(a) > len(b) and a[:n] == b[:n]:
                return ""
            for j in range(n):
                if a[j] != b[j]:
                    after[a[j]].add(b[j])
                    break
        state, out = {}, []  # state: False = on the current path, True = finished

        def dfs(c):
            if c in state:
                return state[c]
            state[c] = False
            for d in after[c]:
                if dfs(d) is False:
                    return False
            state[c] = True
            out.append(c)
            return True

        for c in after:
            if dfs(c) is False:
                return ""
        return "".join(reversed(out))
