class Solution {
    public int jump(int[] nums) {
        int i = 0, jumps = 0;
        while (i < nums.length - 1) {
            if (nums[i] == 0) return -1;  // stranded on a dry depot
            i = Math.min(nums.length - 1, i + nums[i]);
            jumps++;
        }
        return jumps;
    }
}
