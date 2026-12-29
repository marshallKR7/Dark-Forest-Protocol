import java.util.*;

class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> need = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) need.add(new ArrayList<>());
        for (int[] p : prerequisites) need.get(p[0]).add(p[1]);
        boolean[] visited = new boolean[numCourses];
        for (int i = 0; i < numCourses; i++)
            if (!visited[i] && !dfs(i, need, visited)) return false;
        return true;
    }

    private boolean dfs(int c, List<List<Integer>> need, boolean[] visited) {
        if (visited[c]) return false;
        visited[c] = true;
        for (int p : need.get(c)) if (!dfs(p, need, visited)) return false;
        return true;
    }
}
