import java.util.*;

class Solution {
    public List<List<Integer>> permute(int[] nums) {
        List<List<Integer>> res = new ArrayList<>();
        build(nums, 0, res);
        return res;
    }

    private void build(int[] a, int k, List<List<Integer>> res) {
        if (k == a.length) {
            List<Integer> p = new ArrayList<>();
            for (int v : a) p.add(v);
            res.add(p);
            return;
        }
        for (int i = k; i < a.length; i++) {
            int t = a[k]; a[k] = a[i]; a[i] = t;
            build(a, k + 1, res);
        }
    }
}
