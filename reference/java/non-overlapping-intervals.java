import java.util.*;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[1], y[1]));
        int removed = 0;
        long end = Long.MIN_VALUE;
        for (int[] iv : s) {
            if (iv[0] >= end) end = iv[1];
            else removed++;
        }
        return removed;
    }
}
