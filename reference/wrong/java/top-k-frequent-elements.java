import java.util.*;

class Solution {
    public int[] topKFrequent(int[] nums, int k) {
        LinkedHashMap<Integer, Integer> count = new LinkedHashMap<>();
        for (int n : nums) count.merge(n, 1, Integer::sum);
        int[] out = new int[k];
        int i = 0;
        for (int key : count.keySet()) {
            if (i == k) break;
            out[i++] = key;
        }
        return out;
    }
}
