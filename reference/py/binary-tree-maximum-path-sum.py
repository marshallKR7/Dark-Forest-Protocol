class Solution:
    def maxPathSum(self, root):
        best = root.val

        def gain(n):
            nonlocal best
            if n is None:
                return 0
            l = max(gain(n.left), 0)
            r = max(gain(n.right), 0)
            best = max(best, n.val + l + r)
            return n.val + max(l, r)

        gain(root)
        return best
