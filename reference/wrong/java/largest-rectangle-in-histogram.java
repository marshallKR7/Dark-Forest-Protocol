class Solution {
    public int largestRectangleArea(int[] heights) {
        int min = Integer.MAX_VALUE, max = 0;
        for (int h : heights) { min = Math.min(min, h); max = Math.max(max, h); }
        return Math.max(min * heights.length, max);
    }
}
