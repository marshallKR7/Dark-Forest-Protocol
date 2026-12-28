import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> res = new ArrayList<>();
        build(candidates, target, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] c, int remaining, List<Integer> path, List<List<Integer>> res) {
        if (remaining == 0) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = 0; i < c.length && c[i] <= remaining; i++) {
            path.add(c[i]);
            build(c, remaining - c[i], path, res);
            path.remove(path.size() - 1);
        }
    }
}
