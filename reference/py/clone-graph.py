class Solution:
    def cloneGraph(self, node):
        copies = {}

        def clone(n):
            if n in copies:
                return copies[n]
            c = Node(n.val)
            copies[n] = c
            for nb in n.neighbors:
                c.neighbors.append(clone(nb))
            return c

        return clone(node) if node else None
