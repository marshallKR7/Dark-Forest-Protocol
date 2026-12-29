class Solution {
    public boolean canAttendMeetings(int[][] intervals) {
        for (int i = 1; i < intervals.length; i++)
            if (intervals[i][0] < intervals[i - 1][1]) return false;
        return true;
    }
}
