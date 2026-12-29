import java.util.*;

class Solution {
    public int minMeetingRooms(int[][] intervals) {
        int[][] s = intervals.clone();
        Arrays.sort(s, (x, y) -> Integer.compare(x[0], y[0]));
        int rooms = 1;
        for (int i = 1; i < s.length; i++)
            if (s[i][0] < s[i - 1][1]) rooms++;
        return rooms;
    }
}
