class Solution {
    public int maxDepth(TreeNode root) {
        if (root == null || (root.left == null && root.right == null)) return 0;
        return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
    }
}
