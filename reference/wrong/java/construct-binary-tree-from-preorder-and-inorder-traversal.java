import java.util.*;

class Solution {
    private final Map<Integer, Integer> idx = new HashMap<>();
    private int next = 0;

    public TreeNode buildTree(int[] preorder, int[] inorder) {
        for (int i = 0; i < inorder.length; i++) idx.put(inorder[i], i);
        return build(preorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] preorder, int lo, int hi) {
        if (lo > hi || next >= preorder.length) return null;
        TreeNode n = new TreeNode(preorder[next++]);
        int mid = idx.get(n.val);
        n.right = build(preorder, mid + 1, hi);
        n.left = build(preorder, lo, mid - 1);
        return n;
    }
}
