import java.util.*;

public class Codec {

    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        Deque<TreeNode> q = new LinkedList<>();
        q.add(root);
        while (!q.isEmpty()) {
            TreeNode n = q.poll();
            if (n == null) {
                sb.append("#,");
                continue;
            }
            sb.append(n.val).append(',');
            q.add(n.left);
            q.add(n.right);
        }
        return sb.toString();
    }

    public TreeNode deserialize(String data) {
        String[] tok = data.split(",");
        if (tok[0].equals("#")) return null;
        TreeNode root = new TreeNode(Integer.parseInt(tok[0]));
        Deque<TreeNode> q = new ArrayDeque<>();
        q.add(root);
        int i = 1;
        while (!q.isEmpty()) {
            TreeNode n = q.poll();
            if (!tok[i].equals("#")) {
                n.left = new TreeNode(Integer.parseInt(tok[i]));
                q.add(n.left);
            }
            i++;
            if (!tok[i].equals("#")) {
                n.right = new TreeNode(Integer.parseInt(tok[i]));
                q.add(n.right);
            }
            i++;
        }
        return root;
    }
}
