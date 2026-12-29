class Solution {
    public void rotate(int[][] matrix) {
        int n = matrix.length;
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++) {
                int t = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = t;
            }
        for (int top = 0, bot = n - 1; top < bot; top++, bot--) {
            int[] t = matrix[top];
            matrix[top] = matrix[bot];
            matrix[bot] = t;
        }
    }
}
