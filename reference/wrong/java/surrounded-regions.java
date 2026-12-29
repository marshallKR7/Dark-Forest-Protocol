class Solution {
    public void solve(char[][] board) {
        int R = board.length, C = board[0].length;
        for (int r = 1; r < R - 1; r++)
            for (int c = 1; c < C - 1; c++)
                if (board[r][c] == 'O') board[r][c] = 'X';
    }
}
