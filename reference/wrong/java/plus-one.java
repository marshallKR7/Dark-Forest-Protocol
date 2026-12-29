import java.util.*;

class Solution {
    public int[] plusOne(int[] digits) {
        long value = 0;
        for (int d : digits) value = value * 10 + d;
        value++;
        String s = Long.toString(value);
        int[] out = new int[s.length()];
        for (int i = 0; i < s.length(); i++) out[i] = s.charAt(i) - '0';
        return out;
    }
}
