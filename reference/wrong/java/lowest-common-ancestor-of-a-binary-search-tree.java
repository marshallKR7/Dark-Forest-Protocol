class Solution {
    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
        boolean pLeft = p.val < root.val, qLeft = q.val < root.val;
        if (p == root || q == root || pLeft != qLeft) return root;
        return p;
    }
}
