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

    /**
     * Negates every value in the tree. Run on the ORIGINAL after a roundtrip, so a
     * "deserialised" tree that is really the original (stashed in a field by
     * serialize) shows the poisoned values and fails. Iterative: test trees can be
     * deep enough to overflow a recursive walk.
     */
    public static void poison(TreeNode root) {
        Deque<TreeNode> st = new ArrayDeque<>();
        if (root != null) st.push(root);
        while (!st.isEmpty()) {
            TreeNode n = st.pop();
            n.val = -n.val;
            if (n.left != null) st.push(n.left);
            if (n.right != null) st.push(n.right);
        }
    }

    /** Finds the node holding val — for problems whose args are node references. */
    public static TreeNode find(TreeNode root, int val) {
        Deque<TreeNode> st = new ArrayDeque<>();
        if (root != null) st.push(root);
        while (!st.isEmpty()) {
            TreeNode n = st.pop();
            if (n.val == val) return n;
            if (n.right != null) st.push(n.right);
            if (n.left != null) st.push(n.left);
        }
        return null;
    }
}
