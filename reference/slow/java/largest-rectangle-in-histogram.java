class Solution {
    public int largestRectangleArea(int[] heights) {
        int best = 0;
        for (int i = 0; i < heights.length; i++) {
            int m = Integer.MAX_VALUE;
            for (int j = i; j < heights.length; j++) {
                m = Math.min(m, heights[j]);
                best = Math.max(best, m * (j - i + 1));
            }
        }
        return best;
    }
}
