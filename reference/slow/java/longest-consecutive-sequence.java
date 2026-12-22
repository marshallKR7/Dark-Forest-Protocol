class Solution {
    public int longestConsecutive(int[] nums) {
        int best = 0;
        for (int x : nums) {
            int len = 1;
            while (contains(nums, x + len)) len++;
            best = Math.max(best, len);
        }
        return best;
    }
    private boolean contains(int[] a, int v) {
        for (int y : a) if (y == v) return true;
        return false;
    }
}
