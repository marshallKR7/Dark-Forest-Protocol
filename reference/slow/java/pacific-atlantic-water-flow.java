import java.util.*;

class Solution {
    public List<List<Integer>> pacificAtlantic(int[][] h) {
        int R = h.length, C = h[0].length;
        int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
        List<List<Integer>> out = new ArrayList<>();
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++) {
                boolean[][] seen = new boolean[R][C];
                Deque<int[]> q = new ArrayDeque<>();
                q.add(new int[]{r, c});
                seen[r][c] = true;
                boolean pac = false, atl = false;
                while (!q.isEmpty()) {
                    int[] cur = q.poll();
                    if (cur[0] == 0 || cur[1] == 0) pac = true;
                    if (cur[0] == R - 1 || cur[1] == C - 1) atl = true;
                    for (int k = 0; k < 4; k++) {
                        int nr = cur[0] + dr[k], nc = cur[1] + dc[k];
                        if (nr < 0 || nc < 0 || nr >= R || nc >= C || seen[nr][nc]) continue;
                        if (h[nr][nc] > h[cur[0]][cur[1]]) continue;
                        seen[nr][nc] = true;
                        q.add(new int[]{nr, nc});
                    }
                }
                if (pac && atl) out.add(Arrays.asList(r, c));
            }
        return out;
    }
}
