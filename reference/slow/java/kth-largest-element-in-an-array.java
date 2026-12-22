class Solution {
    public int findKthLargest(int[] nums, int k) {
        int target = nums.length - k, lo = 0, hi = nums.length - 1;
        while (true) {
            int pivot = nums[hi], p = lo;
            for (int i = lo; i < hi; i++) {
                if (nums[i] <= pivot) {
                    int t = nums[i]; nums[i] = nums[p]; nums[p] = t;
                    p++;
                }
            }
            int t = nums[p]; nums[p] = nums[hi]; nums[hi] = t;
            if (p == target) return nums[p];
            if (p < target) lo = p + 1; else hi = p - 1;
        }
    }
}
