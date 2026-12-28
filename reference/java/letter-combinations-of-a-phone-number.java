import java.util.*;

class Solution {
    private static final String[] KEYS =
        {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

    public List<String> letterCombinations(String digits) {
        List<String> res = new ArrayList<>();
        if (digits.isEmpty()) return res;
        build(digits, 0, new StringBuilder(), res);
        return res;
    }

    private void build(String d, int i, StringBuilder sb, List<String> res) {
        if (i == d.length()) {
            res.add(sb.toString());
            return;
        }
        for (char ch : KEYS[d.charAt(i) - '0'].toCharArray()) {
            sb.append(ch);
            build(d, i + 1, sb, res);
            sb.deleteCharAt(sb.length() - 1);
        }
    }
}
