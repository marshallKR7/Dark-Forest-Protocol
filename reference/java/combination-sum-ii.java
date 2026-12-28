import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum2(int[] candidates, int target) {
        Arrays.sort(candidates);
        List<List<Integer>> res = new ArrayList<>();
        build(candidates, 0, target, new ArrayList<>(), res);
        return res;
    }

    private void build(int[] c, int start, int remaining, List<Integer> path,
                       List<List<Integer>> res) {
        if (remaining == 0) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int i = start; i < c.length && c[i] <= remaining; i++) {
            if (i > start && c[i] == c[i - 1]) continue;
            path.add(c[i]);
            build(c, i + 1, remaining - c[i], path, res);
            path.remove(path.size() - 1);
        }
    }
}
