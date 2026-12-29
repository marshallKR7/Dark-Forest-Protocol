class Solution {
    public int lengthOfLIS(int[] nums) {
        return go(nums, 0, Integer.MIN_VALUE);
    }

    private int go(int[] nums, int i, long last) {
        if (i == nums.length) return 0;
        int skip = go(nums, i + 1, last);
        if (nums[i] > last) return Math.max(skip, 1 + go(nums, i + 1, nums[i]));
        return skip;
    }
}
