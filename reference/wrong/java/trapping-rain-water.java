class Solution {
    public int trap(int[] height) {
        if (height.length == 0) return 0;
        int max = 0;
        for (int h : height) max = Math.max(max, h);
        int total = 0;
        for (int i = 1; i < height.length - 1; i++) total += max - height[i];
        return total;
    }
}
