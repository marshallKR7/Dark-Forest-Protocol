class Solution {
    public int maxProfit(int[] prices) {
        int hold = Integer.MIN_VALUE / 2, sold = 0, rest = 0;
        for (int p : prices) {
            int h = Math.max(hold, rest - p), s = hold + p, r = Math.max(rest, sold);
            hold = h;
            sold = s;
            rest = r;
        }
        return Math.max(sold, rest);
    }
}
