import java.util.*;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        int removed = 0, end = s[0][1];
        for (int i = 1; i < s.length; i++) {
            if (s[i][0] >= end) end = s[i][1];
            else removed++;
        }
        return removed;
    }
}
