class Solution {
    public boolean isPalindrome(String s) {
        int l = 0, r = s.length() - 1;
        while (l < r) {
            while (l < r && !Character.isLetterOrDigit(s.charAt(l))) l++;
            while (l < r && !Character.isLetterOrDigit(s.charAt(r))) r--;
            char a = s.charAt(l), b = s.charAt(r);
            if (a != b && Math.abs(a - b) != 32) return false;
            l++;
            r--;
        }
        return true;
    }
}
