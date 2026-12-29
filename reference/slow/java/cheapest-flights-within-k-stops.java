import java.util.*;

class Solution {
    private List<List<int[]>> out;
    private int best = Integer.MAX_VALUE, dst;

    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        out = new ArrayList<>();
        for (int i = 0; i < n; i++) out.add(new ArrayList<>());
        for (int[] f : flights) out.get(f[0]).add(new int[]{f[1], f[2]});
        this.dst = dst;
        go(src, 0, k + 1);
        return best == Integer.MAX_VALUE ? -1 : best;
    }

    private void go(int u, int cost, int flightsLeft) {
        if (u == dst) {
            best = Math.min(best, cost);
            return;
        }
        if (flightsLeft == 0) return;
        for (int[] e : out.get(u)) go(e[0], cost + e[1], flightsLeft - 1);
    }
}
