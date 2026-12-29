class Solution {
    public int maxProfit(int[] prices) {
        return go(prices, 0, false);
    }

    private int go(int[] p, int i, boolean holding) {
        if (i >= p.length) return 0;
        int wait = go(p, i + 1, holding);
        if (holding) return Math.max(wait, p[i] + go(p, i + 2, false));
        return Math.max(wait, go(p, i + 1, true) - p[i]);
    }
}
