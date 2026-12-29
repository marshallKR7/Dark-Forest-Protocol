import java.util.*;

class Solution {
    public boolean canPartition(int[] nums) {
        int[] a = nums.clone();
        Arrays.sort(a);
        int left = 0, right = 0;
        for (int i = a.length - 1; i >= 0; i--) {
            if (left <= right) left += a[i];
            else right += a[i];
        }
        return left == right;
    }
}
