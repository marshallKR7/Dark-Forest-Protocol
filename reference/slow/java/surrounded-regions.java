import java.util.*;

class Solution {
    public void solve(char[][] board) {
        int R = board.length, C = board[0].length;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        boolean[][] capture = new boolean[R][C];
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                if (board[r][c] != 'O') continue;
                boolean[][] seen = new boolean[R][C];
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c});
                seen[r][c] = true;
                boolean edge = false;
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    if (cur[0] == 0 || cur[1] == 0 || cur[0] == R - 1 || cur[1] == C - 1) edge = true;
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || seen[nr][nc] || board[nr][nc] != 'O') continue;
                        seen[nr][nc] = true;
                        q.add(new int[]{nr, nc});
                    }
                }
                capture[r][c] = !edge;
            }
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (capture[r][c]) board[r][c] = 'X';
    }
}
