import java.util.*;

class Solution {
    public List<List<Integer>> combinationSum2(int[] candidates, int target) {
        Arrays.sort(candidates);
        Set<List<Integer>> seen = new HashSet<>();
        build(candidates, 0, target, new ArrayList<>(), seen);
        return new ArrayList<>(seen);
    }

    private void build(int[] c, int start, int remaining, List<Integer> path,
                       Set<List<Integer>> seen) {
        if (remaining == 0) {
            seen.add(new ArrayList<>(path));
            return;
        }
        for (int i = start; i < c.length && c[i] <= remaining; i++) {
            path.add(c[i]);
            build(c, i + 1, remaining - c[i], path, seen);
            path.remove(path.size() - 1);
        }
    }
}
