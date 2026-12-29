class Solution {
    private int[][] m, best;

    public int longestIncreasingPath(int[][] matrix) {
        m = matrix;
        best = new int[m.length][m[0].length];
        int out = 0;
        for (int r = 0; r < m.length; r++)
            for (int c = 0; c < m[0].length; c++)
                out = Math.max(out, dfs(r, c));
        return out;
    }

    private int dfs(int r, int c) {
        if (best[r][c] != 0) return best[r][c];
        int v = 1;
        if (r > 0 && m[r - 1][c] > m[r][c]) v = Math.max(v, 1 + dfs(r - 1, c));
        if (r + 1 < m.length && m[r + 1][c] > m[r][c]) v = Math.max(v, 1 + dfs(r + 1, c));
        if (c > 0 && m[r][c - 1] > m[r][c]) v = Math.max(v, 1 + dfs(r, c - 1));
        if (c + 1 < m[0].length && m[r][c + 1] > m[r][c]) v = Math.max(v, 1 + dfs(r, c + 1));
        return best[r][c] = v;
    }
}
