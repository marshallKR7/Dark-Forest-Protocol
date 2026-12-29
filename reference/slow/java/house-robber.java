class Solution {
    public int rob(int[] nums) {
        return best(nums, nums.length - 1);
    }

    private int best(int[] nums, int i) {
        if (i < 0) return 0;
        return Math.max(best(nums, i - 1), best(nums, i - 2) + nums[i]);
    }
}
