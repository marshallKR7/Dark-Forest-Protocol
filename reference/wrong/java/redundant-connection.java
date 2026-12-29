import java.util.*;

class Solution {
    public int[] findRedundantConnection(int[][] edges) {
        int n = edges.length;
        int[] deg = new int[n + 1];
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            adj.get(e[1]).add(e[0]);
            deg[e[0]]++;
            deg[e[1]]++;
        }
        // Peel leaves until only the cycle is left.
        boolean[] gone = new boolean[n + 1];
        Deque<Integer> q = new ArrayDeque<>();
        for (int i = 1; i <= n; i++) if (deg[i] == 1) q.add(i);
        while (!q.isEmpty()) {
            int x = q.poll();
            gone[x] = true;
            for (int y : adj.get(x)) if (!gone[y] && --deg[y] == 1) q.add(y);
        }
        for (int[] e : edges) if (!gone[e[0]] && !gone[e[1]]) return e;
        return new int[0];
    }
}
