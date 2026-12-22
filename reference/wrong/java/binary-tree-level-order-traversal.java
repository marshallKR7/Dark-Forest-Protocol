import java.util.*;

class Solution {
    public List<List<Integer>> levelOrder(TreeNode root) {
        List<List<Integer>> out = new ArrayList<>();
        Deque<TreeNode> q = new ArrayDeque<>();
        if (root != null) q.add(root);
        while (!q.isEmpty()) {
            List<Integer> level = new ArrayList<>();
            for (int k = q.size(); k > 0; k--) {
                TreeNode n = q.poll();
                level.add(n.val);
                if (n.right != null) q.add(n.right);
                if (n.left != null) q.add(n.left);
            }
            out.add(level);
        }
        return out;
    }
}
