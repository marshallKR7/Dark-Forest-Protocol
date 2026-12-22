class Solution {
    public int goodNodes(TreeNode root) {
        return 1 + count(root.left, root.val) + count(root.right, root.val);
    }

    private int count(TreeNode n, int parent) {
        if (n == null) return 0;
        return (n.val >= parent ? 1 : 0) + count(n.left, n.val) + count(n.right, n.val);
    }
}
