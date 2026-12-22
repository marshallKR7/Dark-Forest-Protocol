import java.util.*;

class Solution {
    public boolean isSameTree(TreeNode p, TreeNode q) {
        List<Integer> a = new ArrayList<>(), b = new ArrayList<>();
        walk(p, a);
        walk(q, b);
        return a.equals(b);
    }

    private void walk(TreeNode n, List<Integer> out) {
        if (n == null) return;
        walk(n.left, out);
        out.add(n.val);
        walk(n.right, out);
    }
}
