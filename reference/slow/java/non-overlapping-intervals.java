import java.util.*;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        int n = intervals.length;
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[1], y[1]));
        int[] keep = new int[n];
        int best = 0;
        for (int i = 0; i < n; i++) {
            keep[i] = 1;
            for (int j = 0; j < i; j++)
                if (s[j][1] <= s[i][0]) keep[i] = Math.max(keep[i], keep[j] + 1);
            best = Math.max(best, keep[i]);
        }
        return n - best;
    }
}
