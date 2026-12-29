import java.util.*;

class Solution {
    public void wallsAndGates(int[][] rooms) {
        int R = rooms.length, C = rooms[0].length;
        int[] q = new int[R * C];
        int head = 0, tail = 0;
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (rooms[r][c] == 0) q[tail++] = r * C + c;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        while (head < tail) {
            int cur = q[head++], r = cur / C, c = cur % C;
            for (int k = 0; k < 4; k++) {
                int nr = r + dr[k], nc = c + dc[k];
                if (nr < 0 || nc < 0 || nr >= R || nc >= C || rooms[nr][nc] != Integer.MAX_VALUE) continue;
                rooms[nr][nc] = rooms[r][c] + 1;
                q[tail++] = nr * C + nc;
            }
        }
    }
}
