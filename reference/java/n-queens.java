import java.util.*;

class Solution {
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> res = new ArrayList<>();
        char[][] board = new char[n][n];
        for (char[] row : board) Arrays.fill(row, '.');
        place(0, board, new boolean[n], new boolean[2 * n - 1], new boolean[2 * n - 1], res);
        return res;
    }

    private void place(int r, char[][] board, boolean[] cols, boolean[] diag, boolean[] anti,
                       List<List<String>> res) {
        int n = board.length;
        if (r == n) {
            List<String> out = new ArrayList<>();
            for (char[] row : board) out.add(new String(row));
            res.add(out);
            return;
        }
        for (int c = 0; c < n; c++) {
            if (cols[c] || diag[r - c + n - 1] || anti[r + c]) continue;
            cols[c] = diag[r - c + n - 1] = anti[r + c] = true;
            board[r][c] = 'Q';
            place(r + 1, board, cols, diag, anti, res);
            board[r][c] = '.';
            cols[c] = diag[r - c + n - 1] = anti[r + c] = false;
        }
    }
}
