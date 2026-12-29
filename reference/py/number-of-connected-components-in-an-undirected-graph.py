class Solution:
    def countComponents(self, n, edges):
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = [False] * n

        def dfs(x):
            seen[x] = True
            for y in adj[x]:
                if not seen[y]:
                    dfs(y)

        count = 0
        for x in range(n):
            if not seen[x]:
                count += 1
                dfs(x)
        return count
