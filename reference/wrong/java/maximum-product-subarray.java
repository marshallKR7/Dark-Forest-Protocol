class Solution {
    public int maxProduct(int[] nums) {
        int best = nums[0], hi = nums[0];
        for (int i = 1; i < nums.length; i++) {
            hi = Math.max(nums[i], hi * nums[i]);
            best = Math.max(best, hi);
        }
        return best;
    }
}
