class Solution {
    public int reverseBits(int n) {
        String rev = new StringBuilder(Integer.toBinaryString(n)).reverse().toString();
        return (int) Long.parseLong(rev, 2);
    }
}
