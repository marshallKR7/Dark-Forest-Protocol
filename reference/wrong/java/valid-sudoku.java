import java.util.*;

class Solution {
    public boolean isValidSudoku(char[][] board) {
        for (int r = 0; r < board.length; r++) {
            Set<Character> seen = new HashSet<>();
            for (char ch : board[r]) if (ch != '.' && !seen.add(ch)) return false;
        }
        for (int c = 0; c < 9; c++) {
            Set<Character> seen = new HashSet<>();
            for (int r = 0; r < board.length; r++) {
                if (c >= board[r].length) continue;
                char ch = board[r][c];
                if (ch != '.' && !seen.add(ch)) return false;
            }
        }
        return true;
    }
}
