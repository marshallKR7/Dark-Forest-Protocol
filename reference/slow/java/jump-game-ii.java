class Solution {
    public int jump(int[] nums) {
        return from(nums, 0);
    }

    private int from(int[] nums, int i) {
        if (i >= nums.length - 1) return 0;
        int best = Integer.MAX_VALUE;
        for (int step = 1; step <= nums[i]; step++) {
            int sub = from(nums, i + step);
            if (sub != Integer.MAX_VALUE) best = Math.min(best, sub + 1);
        }
        return best;
    }
}
