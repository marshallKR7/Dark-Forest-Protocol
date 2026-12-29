import java.util.*;

class Solution {
    private int R, C;
    private int[][] h;

    public List<List<Integer>> pacificAtlantic(int[][] heights) {
        h = heights;
        R = h.length;
        C = h[0].length;
        boolean[][] pac = new boolean[R][C], atl = new boolean[R][C];
        for (int c = 0; c < C; c++) {
            climb(pac, 0, c, -1);
            climb(atl, R - 1, c, -1);
        }
        for (int r = 0; r < R; r++) {
            climb(pac, r, 0, -1);
            climb(atl, r, C - 1, -1);
        }
        List<List<Integer>> out = new ArrayList<>();
        for (int r = 0; r < R; r++)
            for (int c = 0; c < C; c++)
                if (pac[r][c] && atl[r][c]) out.add(Arrays.asList(r, c));
        return out;
    }

    private void climb(boolean[][] seen, int r, int c, int from) {
        if (r < 0 || c < 0 || r >= R || c >= C || seen[r][c] || h[r][c] <= from) return;
        seen[r][c] = true;
        climb(seen, r + 1, c, h[r][c]);
        climb(seen, r - 1, c, h[r][c]);
        climb(seen, r, c + 1, h[r][c]);
        climb(seen, r, c - 1, h[r][c]);
    }
}
