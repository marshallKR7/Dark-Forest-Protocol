import java.util.*;

class Solution {
    public int networkDelayTime(int[][] times, int n, int k) {
        List<List<int[]>> adj = new ArrayList<>();
        for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
        for (int[] t : times) adj.get(t[0]).add(new int[]{t[1], t[2]});
        int[] dist = new int[n + 1];
        boolean[] seen = new boolean[n + 1];
        PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
        pq.add(new int[]{0, k});
        seen[k] = true;
        while (!pq.isEmpty()) {
            int[] top = pq.poll();
            for (int[] e : adj.get(top[1])) {
                if (seen[e[0]]) continue;
                seen[e[0]] = true;
                dist[e[0]] = top[0] + e[1];
                pq.add(new int[]{dist[e[0]], e[0]});
            }
        }
        int worst = 0;
        for (int i = 1; i <= n; i++) {
            if (!seen[i]) return -1;
            worst = Math.max(worst, dist[i]);
        }
        return worst;
    }
}
