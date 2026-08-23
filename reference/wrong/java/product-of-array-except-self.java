class Solution {
    public int[] productExceptSelf(int[] nums) {
        int total = 1;
        for (int n : nums) total *= n;
        int[] answer = new int[nums.length];
        for (int i = 0; i < nums.length; i++) answer[i] = total / nums[i];
        return answer;
    }
}
