class Solution {
    public int findDuplicate(int[] nums) {
        long n = nums.length - 1, sum = 0;
        for (int x : nums) sum += x;
        return (int) (sum - n * (n + 1) / 2);
    }
}
