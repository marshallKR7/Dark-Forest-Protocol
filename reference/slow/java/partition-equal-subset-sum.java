class Solution {
    public boolean canPartition(int[] nums) {
        int total = 0;
        for (int x : nums) total += x;
        if (total % 2 == 1) return false;
        return pick(nums, 0, total / 2);
    }

    private boolean pick(int[] nums, int i, int left) {
        if (left == 0) return true;
        if (i == nums.length || left < 0) return false;
        return pick(nums, i + 1, left - nums[i]) || pick(nums, i + 1, left);
    }
}
