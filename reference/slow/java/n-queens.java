import java.util.*;

class Solution {
    public List<List<String>> solveNQueens(int n) {
        List<List<String>> res = new ArrayList<>();
        fill(0, new int[n], res);
        return res;
    }

    private void fill(int r, int[] q, List<List<String>> res) {
        int n = q.length;
        if (r == n) {
            if (valid(q)) {
                List<String> out = new ArrayList<>();
                for (int c : q) {
                    char[] row = new char[n];
                    Arrays.fill(row, '.');
                    row[c] = 'Q';
                    out.add(new String(row));
                }
                res.add(out);
            }
            return;
        }
        for (int c = 0; c < n; c++) {
            q[r] = c;
            fill(r + 1, q, res);
        }
    }

    private boolean valid(int[] q) {
        for (int i = 0; i < q.length; i++)
            for (int j = i + 1; j < q.length; j++)
                if (q[i] == q[j] || Math.abs(q[i] - q[j]) == j - i) return false;
        return true;
    }
}
