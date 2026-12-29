class Solution {
    public int maxCoins(int[] nums) {
        int n = nums.length + 2;
        int[] a = new int[n];
        a[0] = a[n - 1] = 1;
        for (int i = 0; i < nums.length; i++) a[i + 1] = nums[i];
        int[][] dp = new int[n][n];
        for (int gap = 2; gap < n; gap++)
            for (int lo = 0; lo + gap < n; lo++) {
                int hi = lo + gap, best = 0;
                for (int k = lo + 1; k < hi; k++)
                    best = Math.max(best, a[lo] * a[k] * a[hi] + dp[lo][k] + dp[k][hi]);
                dp[lo][hi] = best;
            }
        return dp[0][n - 1];
    }
}
