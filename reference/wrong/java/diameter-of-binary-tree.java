class Solution {
    public int diameterOfBinaryTree(TreeNode root) {
        return height(root.left) + height(root.right);
    }

    private int height(TreeNode n) {
        return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
    }
}
