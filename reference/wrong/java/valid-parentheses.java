class Solution {
    public boolean isValid(String s) {
        int a = 0, b = 0, c = 0;
        for (char ch : s.toCharArray()) {
            if (ch == '(') a++; else if (ch == ')') a--;
            else if (ch == '[') b++; else if (ch == ']') b--;
            else if (ch == '{') c++; else if (ch == '}') c--;
            if (a < 0 || b < 0 || c < 0) return false;
        }
        return a == 0 && b == 0 && c == 0;
    }
}
