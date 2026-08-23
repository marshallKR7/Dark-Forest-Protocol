class Solution {
    public int maxProfit(int[] prices) {
        int low = Integer.MAX_VALUE, best = 0;
        for (int p : prices) {
            if (p < low) low = p;
            else if (p - low > best) best = p - low;
        }
        return best;
    }
}
