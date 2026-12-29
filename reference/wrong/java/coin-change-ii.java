class Solution {
    public int change(int amount, int[] coins) {
        int[] ways = new int[amount + 1];
        ways[0] = 1;
        for (int a = 1; a <= amount; a++)
            for (int c : coins)
                if (c <= a) ways[a] += ways[a - c];
        return ways[amount];
    }
}
