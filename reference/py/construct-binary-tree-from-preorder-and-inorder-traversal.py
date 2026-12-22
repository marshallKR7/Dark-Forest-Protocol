class Solution:
    def buildTree(self, preorder, inorder):
        idx = {v: i for i, v in enumerate(inorder)}
        values = iter(preorder)

        def build(lo, hi):
            if lo > hi:
                return None
            n = TreeNode(next(values))
            mid = idx[n.val]
            n.left = build(lo, mid - 1)
            n.right = build(mid + 1, hi)
            return n

        return build(0, len(inorder) - 1)
