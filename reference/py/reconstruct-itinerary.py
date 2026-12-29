class Solution:
    def findItinerary(self, tickets):
        out = {}
        for a, b in sorted(tickets, reverse=True):
            out.setdefault(a, []).append(b)
        route, stack = [], ["JFK"]
        while stack:
            while out.get(stack[-1]):
                stack.append(out[stack[-1]].pop())
            route.append(stack.pop())
        return route[::-1]
