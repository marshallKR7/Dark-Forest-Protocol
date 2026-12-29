import java.util.*;

class Solution {
    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        int[] price = new int[n];
        Arrays.fill(price, Integer.MAX_VALUE);
        price[src] = 0;
        for (int round = 0; round <= k; round++)
            for (int[] f : flights) {
                if (price[f[0]] == Integer.MAX_VALUE) continue;
                price[f[1]] = Math.min(price[f[1]], price[f[0]] + f[2]);
            }
        return price[dst] == Integer.MAX_VALUE ? -1 : price[dst];
    }
}
