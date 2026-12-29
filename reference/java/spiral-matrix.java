import java.util.*;

class Solution {
    public List<Integer> spiralOrder(int[][] matrix) {
        List<Integer> out = new ArrayList<>();
        int top = 0, bot = matrix.length - 1, left = 0, right = matrix[0].length - 1;
        while (top <= bot && left <= right) {
            for (int c = left; c <= right; c++) out.add(matrix[top][c]);
            for (int r = top + 1; r <= bot; r++) out.add(matrix[r][right]);
            if (top < bot) for (int c = right - 1; c >= left; c--) out.add(matrix[bot][c]);
            if (left < right) for (int r = bot - 1; r > top; r--) out.add(matrix[r][left]);
            top++; bot--; left++; right--;
        }
        return out;
    }
}
