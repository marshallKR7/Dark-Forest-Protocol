import java.util.*;

class Solution {
    public boolean isValidSudoku(char[][] board) {
        Set<Character>[] rows = newSets(9), cols = newSets(9), blocks = newSets(9);
        for (int r = 0; r < board.length; r++) {
            for (int c = 0; c < board[r].length; c++) {
                char ch = board[r][c];
                if (ch == '.') continue;
                int b = (r / 3) * 3 + (c / 3);
                if (!rows[r].add(ch) || !cols[c].add(ch) || !blocks[b].add(ch)) return false;
            }
        }
        return true;
    }

    private Set<Character>[] newSets(int n) {
        Set<Character>[] s = new HashSet[n];
        for (int i = 0; i < n; i++) s[i] = new HashSet<>();
        return s;
    }
}
