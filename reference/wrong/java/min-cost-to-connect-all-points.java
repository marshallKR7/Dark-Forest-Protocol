class Solution {
    public int minCostConnectPoints(int[][] points) {
        int n = points.length;
        boolean[] used = new boolean[n];
        used[0] = true;
        int cur = 0, total = 0;
        for (int round = 1; round < n; round++) {
            int pick = -1, bestD = Integer.MAX_VALUE;
            for (int v = 0; v < n; v++) {
                if (used[v]) continue;
                int d = Math.abs(points[cur][0] - points[v][0]) + Math.abs(points[cur][1] - points[v][1]);
                if (d < bestD) { bestD = d; pick = v; }
            }
            used[pick] = true;
            total += bestD;
            cur = pick;
        }
        return total;
    }
}
