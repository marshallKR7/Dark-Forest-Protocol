import java.util.*;

class Solution {
    public int missingNumber(int[] nums) {
        int[] a = nums.clone();
        Arrays.sort(a);
        for (int i = 0; i < a.length; i++) if (a[i] != i) return i;
        return 0;
    }
}
