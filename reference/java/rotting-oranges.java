class Solution {
    public int orangesRotting(int[][] grid) {
        int R = grid.length, C = grid[0].length, fresh = 0;
        int[] q = new int[R * C];
        int head = 0, tail = 0;
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (grid[r][c] == 2) q[tail++] = r * C + c;
                else if (grid[r][c] == 1) fresh++;
            }
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        int minutes = 0;
        while (head < tail && fresh > 0) {
            int end = tail;
            while (head < end) {
                int cur = q[head++], r = cur / C, c = cur % C;
                for (int k = 0; k < 4; k++) {
                    int nr = r + dr[k], nc = c + dc[k];
                    if (nr < 0 || nc < 0 || nr >= R || nc >= C || grid[nr][nc] != 1) continue;
                    grid[nr][nc] = 2;
                    fresh--;
                    q[tail++] = nr * C + nc;
                }
            }
            minutes++;
        }
        return fresh == 0 ? minutes : -1;
    }
}
