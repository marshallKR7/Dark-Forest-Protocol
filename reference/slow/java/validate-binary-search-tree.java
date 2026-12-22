class Solution {
    public boolean isValidBST(TreeNode root) {
        if (root == null) return true;
        if (root.left != null && max(root.left) >= root.val) return false;
        if (root.right != null && min(root.right) <= root.val) return false;
        return isValidBST(root.left) && isValidBST(root.right);
    }

    private int max(TreeNode n) {
        int m = n.val;
        if (n.left != null) m = Math.max(m, max(n.left));
        if (n.right != null) m = Math.max(m, max(n.right));
        return m;
    }

    private int min(TreeNode n) {
        int m = n.val;
        if (n.left != null) m = Math.min(m, min(n.left));
        if (n.right != null) m = Math.min(m, min(n.right));
        return m;
    }
}
