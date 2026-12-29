class Solution {
    public boolean canJump(int[] nums) {
        return from(nums, 0);
    }

    private boolean from(int[] nums, int i) {
        if (i >= nums.length - 1) return true;
        for (int step = nums[i]; step >= 1; step--)
            if (from(nums, i + step)) return true;
        return false;
    }
}
