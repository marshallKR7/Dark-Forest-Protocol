class Solution:
    def diameterOfBinaryTree(self, root):
        best = 0

        def height(n):
            nonlocal best
            if n is None:
                return 0
            l, r = height(n.left), height(n.right)
            best = max(best, l + r)
            return 1 + max(l, r)

        height(root)
        return best
