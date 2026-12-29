import java.util.*;

class Solution {
    public int maxCoins(int[] nums) {
        List<Integer> b = new ArrayList<>();
        for (int x : nums) b.add(x);
        int total = 0;
        while (!b.isEmpty()) {
            int k = 0;
            for (int i = 1; i < b.size(); i++) if (b.get(i) < b.get(k)) k = i;
            int left = k > 0 ? b.get(k - 1) : 1, right = k + 1 < b.size() ? b.get(k + 1) : 1;
            total += left * b.get(k) * right;
            b.remove(k);
        }
        return total;
    }
}
