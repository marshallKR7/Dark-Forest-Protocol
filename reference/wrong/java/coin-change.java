import java.util.*;

class Solution {
    public int coinChange(int[] coins, int amount) {
        int[] cs = coins.clone();
        Arrays.sort(cs);
        int count = 0;
        for (int i = cs.length - 1; i >= 0 && amount > 0; i--) {
            count += amount / cs[i];
            amount %= cs[i];
        }
        return amount == 0 ? count : -1;
    }
}
