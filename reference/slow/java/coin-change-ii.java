class Solution {
    public int change(int amount, int[] coins) {
        return go(coins, 0, amount);
    }

    private int go(int[] coins, int i, int left) {
        if (left == 0) return 1;
        if (i == coins.length || left < 0) return 0;
        return go(coins, i, left - coins[i]) + go(coins, i + 1, left);
    }
}
