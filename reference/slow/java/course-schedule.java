import java.util.*;

class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> need = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) need.add(new ArrayList<>());
        for (int[] p : prerequisites) need.get(p[0]).add(p[1]);
        boolean[] onPath = new boolean[numCourses];
        for (int i = 0; i < numCourses; i++) if (!dfs(i, need, onPath)) return false;
        return true;
    }

    private boolean dfs(int c, List<List<Integer>> need, boolean[] onPath) {
        if (onPath[c]) return false;
        onPath[c] = true;
        for (int p : need.get(c)) if (!dfs(p, need, onPath)) return false;
        onPath[c] = false;
        return true;
    }
}
