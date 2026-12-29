import java.util.*;

class Solution {
    private List<List<Integer>> need;
    private boolean[] onPath, placed;
    private List<Integer> order;

    public int[] findOrder(int numCourses, int[][] prerequisites) {
        need = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) need.add(new ArrayList<>());
        for (int[] p : prerequisites) need.get(p[0]).add(p[1]);
        onPath = new boolean[numCourses];
        placed = new boolean[numCourses];
        order = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) if (!dfs(i)) return new int[0];
        int[] out = new int[numCourses];
        for (int i = 0; i < numCourses; i++) out[i] = order.get(i);
        return out;
    }

    private boolean dfs(int c) {
        if (onPath[c]) return false;
        onPath[c] = true;
        for (int p : need.get(c)) if (!dfs(p)) return false;
        onPath[c] = false;
        if (!placed[c]) {
            placed[c] = true;
            order.add(c);
        }
        return true;
    }
}
