import java.util.*;

class Solution {
    public boolean canAttendMeetings(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        for (int i = 1; i < s.length; i++)
            if (s[i][0] < s[i - 1][1]) return false;
        return true;
    }
}
