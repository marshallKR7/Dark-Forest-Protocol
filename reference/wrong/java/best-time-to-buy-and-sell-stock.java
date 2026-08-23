class Solution {
    public int maxProfit(int[] prices) {
        int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
        for (int p : prices) { lo = Math.min(lo, p); hi = Math.max(hi, p); }
        return hi - lo;
    }
}
