import java.util.*;

class KthLargest {
    private final List<Integer> all = new ArrayList<>();
    private final int k;

    public KthLargest(int k, int[] nums) {
        this.k = k;
        for (int v : nums) all.add(v);
    }

    public int add(int val) {
        all.add(val);
        Collections.sort(all);
        return all.get(all.size() - k);
    }
}
