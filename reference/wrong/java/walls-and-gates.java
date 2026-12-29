import java.util.*;

class Solution {
    public void wallsAndGates(int[][] rooms) {
        int R = rooms.length, C = rooms[0].length;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (rooms[r][c] != 0) continue;
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c});
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || rooms[nr][nc] != Integer.MAX_VALUE) continue;
                        rooms[nr][nc] = rooms[cur[0]][cur[1]] + 1;
                        q.add(new int[]{nr, nc});
                    }
                }
            }
    }
}
