class Solution {
    public int findTargetSumWays(int[] nums, int target) {
        int total = 0;
        for (int x : nums) total += x;
        int need = Math.max(0, (total + target) / 2);
        int[] ways = new int[Math.max(need, total) + 1];
        ways[0] = 1;
        for (int x : nums)
            for (int s = ways.length - 1; s >= x; s--)
                ways[s] += ways[s - x];
        return ways[need];
    }
}
