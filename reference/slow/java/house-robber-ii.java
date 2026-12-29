class Solution {
    public int rob(int[] nums) {
        int n = nums.length;
        if (n == 1) return nums[0];
        return Math.max(best(nums, 0, n - 2), best(nums, 1, n - 1));
    }

    private int best(int[] nums, int lo, int i) {
        if (i < lo) return 0;
        return Math.max(best(nums, lo, i - 1), best(nums, lo, i - 2) + nums[i]);
    }
}
