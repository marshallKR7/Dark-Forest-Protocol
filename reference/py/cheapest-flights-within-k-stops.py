class Solution:
    def findCheapestPrice(self, n, flights, src, dst, k):
        price = [float("inf")] * n
        price[src] = 0
        for _ in range(k + 1):
            nxt = price[:]
            for a, b, p in flights:
                if price[a] + p < nxt[b]:
                    nxt[b] = price[a] + p
            price = nxt
        return -1 if price[dst] == float("inf") else price[dst]
