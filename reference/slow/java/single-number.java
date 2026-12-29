class Solution {
    public int singleNumber(int[] nums) {
        for (int v : nums) {
            int c = 0;
            for (int w : nums) if (w == v) c++;
            if (c == 1) return v;
        }
        return 0;
    }
}
