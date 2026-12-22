import java.util.*;

class Solution {
    public int findKthLargest(int[] nums, int k) {
        TreeSet<Integer> distinct = new TreeSet<>(Collections.reverseOrder());
        for (int v : nums) distinct.add(v);
        Iterator<Integer> it = distinct.iterator();
        int ans = 0;
        for (int i = 0; i < k && it.hasNext(); i++) ans = it.next();
        return ans;
    }
}
