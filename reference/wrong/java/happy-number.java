class Solution {
    public boolean isHappy(int n) {
        while (n >= 10) {
            int s = 0;
            for (int m = n; m > 0; m /= 10) s += (m % 10) * (m % 10);
            n = s;
        }
        return n == 1;
    }
}
