class Solution:
    def goodNodes(self, root):
        def count(n, max_so_far):
            if n is None:
                return 0
            m = max(max_so_far, n.val)
            return (n.val >= max_so_far) + count(n.left, m) + count(n.right, m)

        return count(root, root.val)
