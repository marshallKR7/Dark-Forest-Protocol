import java.util.*;

class Solution {
    public List<Integer> rightSideView(TreeNode root) {
        List<Integer> out = new ArrayList<>();
        for (TreeNode n = root; n != null; n = n.right) out.add(n.val);
        return out;
    }
}
