class Solution {
    public int longestIncreasingPath(int[][] matrix) {
        int R = matrix.length, C = matrix[0].length, out = 0;
        int[][] up = new int[R][C], down = new int[R][C];
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                up[r][c] = down[r][c] = 1;
                if (r > 0 && matrix[r - 1][c] < matrix[r][c]) up[r][c] = Math.max(up[r][c], up[r - 1][c] + 1);
                if (c > 0 && matrix[r][c - 1] < matrix[r][c]) up[r][c] = Math.max(up[r][c], up[r][c - 1] + 1);
                if (r > 0 && matrix[r - 1][c] > matrix[r][c]) down[r][c] = Math.max(down[r][c], down[r - 1][c] + 1);
                if (c > 0 && matrix[r][c - 1] > matrix[r][c]) down[r][c] = Math.max(down[r][c], down[r][c - 1] + 1);
                out = Math.max(out, Math.max(up[r][c], down[r][c]));
            }
        return out;
    }
}
