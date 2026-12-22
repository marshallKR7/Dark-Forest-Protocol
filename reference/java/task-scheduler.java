class Solution {
    public int leastInterval(char[] tasks, int n) {
        int[] count = new int[26];
        int max = 0;
        for (char t : tasks) max = Math.max(max, ++count[t - 'A']);
        int tied = 0;
        for (int c : count) if (c == max) tied++;
        return Math.max(tasks.length, (max - 1) * (n + 1) + tied);
    }
}
