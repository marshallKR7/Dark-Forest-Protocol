class Solution:
    def findOrder(self, numCourses, prerequisites):
        need = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            need[a].append(b)
        state = [0] * numCourses
        order = []

        def visit(c):
            if state[c] == 1:
                return False
            if state[c] == 2:
                return True
            state[c] = 1
            for p in need[c]:
                if not visit(p):
                    return False
            state[c] = 2
            order.append(c)
            return True

        for c in range(numCourses):
            if not visit(c):
                return []
        return order
