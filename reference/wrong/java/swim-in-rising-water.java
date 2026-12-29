class Solution {
    public int swimInWater(int[][] grid) {
        int n = grid.length;
        int[][] dp = new int[n][n];
        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++) {
                if (r == 0 && c == 0) { dp[r][c] = grid[0][0]; continue; }
                int from = Integer.MAX_VALUE;
                if (r > 0) from = Math.min(from, dp[r - 1][c]);
                if (c > 0) from = Math.min(from, dp[r][c - 1]);
                dp[r][c] = Math.max(from, grid[r][c]);
            }
        return dp[n - 1][n - 1];
    }
}
