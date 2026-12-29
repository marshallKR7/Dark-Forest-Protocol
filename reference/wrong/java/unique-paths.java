class Solution {
    public int uniquePaths(int m, int n) {
        return (int) (fact(m + n - 2) / (fact(m - 1) * fact(n - 1)));
    }

    private long fact(int k) {
        long f = 1;
        for (int i = 2; i <= k; i++) f *= i;
        return f;
    }
}
