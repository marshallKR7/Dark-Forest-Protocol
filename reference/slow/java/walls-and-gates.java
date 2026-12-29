import java.util.*;

class Solution {
    public void wallsAndGates(int[][] rooms) {
        int R = rooms.length, C = rooms[0].length;
        int[][] out = new int[R][];
        for (int r = 0; r < R; r++) out[r] = rooms[r].clone();
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (rooms[r][c] != Integer.MAX_VALUE) continue;
                boolean[][] seen = new boolean[R][C];
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c, 0});
                seen[r][c] = true;
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    if (rooms[cur[0]][cur[1]] == 0) { out[r][c] = cur[2]; break; }
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || seen[nr][nc] || rooms[nr][nc] == -1) continue;
                        seen[nr][nc] = true;
                        q.add(new int[]{nr, nc, cur[2] + 1});
                    }
                }
            }
        for (int r = 0; r < R; r++) rooms[r] = out[r];
    }
}
