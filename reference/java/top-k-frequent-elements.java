import java.util.*;

class Solution {
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> count = new HashMap<>();
        for (int n : nums) count.merge(n, 1, Integer::sum);

        List<Integer>[] buckets = new List[nums.length + 1];
        for (Map.Entry<Integer, Integer> e : count.entrySet()) {
            int c = e.getValue();
            if (buckets[c] == null) buckets[c] = new ArrayList<>();
            buckets[c].add(e.getKey());
        }

        int[] out = new int[k];
        int idx = 0;
        for (int c = buckets.length - 1; c >= 1 && idx < k; c--) {
            if (buckets[c] == null) continue;
            for (int v : buckets[c]) {
                out[idx++] = v;
                if (idx == k) break;
            }
        }
        return out;
    }
}
