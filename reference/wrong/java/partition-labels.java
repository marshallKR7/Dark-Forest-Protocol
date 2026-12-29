import java.util.*;

class Solution {
    public List<Integer> partitionLabels(String s) {
        int[] last = new int[26];
        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
        List<Integer> out = new ArrayList<>();
        int start = 0;
        for (int i = 0; i < s.length(); i++) {
            if (i == last[s.charAt(i) - 'a']) {
                out.add(i - start + 1);
                start = i + 1;
            }
        }
        if (start < s.length()) out.add(s.length() - start);
        return out;
    }
}
