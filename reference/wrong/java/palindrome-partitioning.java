import java.util.*;

class Solution {
    public List<List<String>> partition(String s) {
        List<List<String>> res = new ArrayList<>();
        build(s, 0, new ArrayList<>(), res);
        return res;
    }

    private void build(String s, int start, List<String> path, List<List<String>> res) {
        if (start == s.length()) {
            res.add(new ArrayList<>(path));
            return;
        }
        for (int end = start; end < s.length(); end++) {
            if (s.charAt(start) != s.charAt(end)) continue;
            path.add(s.substring(start, end + 1));
            build(s, end + 1, path, res);
            path.remove(path.size() - 1);
        }
    }
}
