import java.util.*;

class Solution {
    public int maxCoins(int[] nums) {
        List<Integer> b = new ArrayList<>();
        for (int x : nums) b.add(x);
        return go(b);
    }

    private int go(List<Integer> b) {
        if (b.isEmpty()) return 0;
        int best = 0;
        for (int k = 0; k < b.size(); k++) {
            int left = k > 0 ? b.get(k - 1) : 1, right = k + 1 < b.size() ? b.get(k + 1) : 1;
            int v = b.remove(k);
            best = Math.max(best, left * v * right + go(b));
            b.add(k, v);
        }
        return best;
    }
}
