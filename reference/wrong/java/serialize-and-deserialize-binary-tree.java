import java.util.*;

public class Codec {

    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        Deque<TreeNode> q = new ArrayDeque<>();
        if (root != null) q.add(root);
        while (!q.isEmpty()) {
            TreeNode n = q.poll();
            sb.append(n.val).append(',');
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        return sb.toString();
    }

    public TreeNode deserialize(String data) {
        if (data.isEmpty()) return null;
        String[] tok = data.split(",");
        TreeNode[] nodes = new TreeNode[tok.length];
        for (int i = 0; i < tok.length; i++) nodes[i] = new TreeNode(Integer.parseInt(tok[i]));
        for (int i = 0; i < tok.length; i++) {
            if (2 * i + 1 < tok.length) nodes[i].left = nodes[2 * i + 1];
            if (2 * i + 2 < tok.length) nodes[i].right = nodes[2 * i + 2];
        }
        return nodes[0];
    }
}
