import java.util.*;

public class TreeNode {
    public int val;
    public TreeNode left, right;
    public TreeNode() {}
    public TreeNode(int val) { this.val = val; }
    public TreeNode(int val, TreeNode left, TreeNode right) {
        this.val = val; this.left = left; this.right = right;
    }

    /** LeetCode level-order form; null entries are holes. */
    public static TreeNode build(Integer[] vals) {
        if (vals.length == 0 || vals[0] == null) return null;
        TreeNode root = new TreeNode(vals[0]);
        Deque<TreeNode> q = new ArrayDeque<>();
        q.add(root);
        int i = 1;
        while (!q.isEmpty() && i < vals.length) {
            TreeNode cur = q.poll();
            if (i < vals.length) {
                if (vals[i] != null) { cur.left = new TreeNode(vals[i]); q.add(cur.left); }
                i++;
            }
            if (i < vals.length) {
                if (vals[i] != null) { cur.right = new TreeNode(vals[i]); q.add(cur.right); }
                i++;
            }
        }
        return root;
    }

    /** Finds the node holding val — for problems whose args are node references. */
    public static TreeNode find(TreeNode root, int val) {
        if (root == null) return null;
        if (root.val == val) return root;
        TreeNode l = find(root.left, val);
        return l != null ? l : find(root.right, val);
    }
}
