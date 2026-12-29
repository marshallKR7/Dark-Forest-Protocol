class Solution:
    def canFinish(self, numCourses, prerequisites):
        need = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            need[a].append(b)
        state = [0] * numCourses  # 0 unvisited, 1 on the current path, 2 finished

        def ok(c):
            if state[c] == 1:
                return False
            if state[c] == 2:
                return True
            state[c] = 1
            for p in need[c]:
                if not ok(p):
                    return False
            state[c] = 2
            return True

        return all(ok(c) for c in range(numCourses))
