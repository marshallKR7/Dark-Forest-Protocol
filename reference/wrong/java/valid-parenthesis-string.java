class Solution {
    public boolean checkValidString(String s) {
        int open = 0;
        for (char c : s.toCharArray()) {
            if (c == ')') open--;
            else open++;
            if (open < 0) return false;
        }
        return true;
    }
}
