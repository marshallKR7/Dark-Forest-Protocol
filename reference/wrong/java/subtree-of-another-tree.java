class Solution {
    public boolean isSubtree(TreeNode root, TreeNode subRoot) {
        return same(find(root, subRoot.val), subRoot);
    }

    private TreeNode find(TreeNode n, int v) {
        if (n == null) return null;
        if (n.val == v) return n;
        TreeNode l = find(n.left, v);
        return l != null ? l : find(n.right, v);
    }

    private boolean same(TreeNode a, TreeNode b) {
        if (a == null || b == null) return a == b;
        return a.val == b.val && same(a.left, b.left) && same(a.right, b.right);
    }
}
