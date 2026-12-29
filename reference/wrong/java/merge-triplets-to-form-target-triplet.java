class Solution {
    public boolean mergeTriplets(int[][] triplets, int[] target) {
        boolean x = false, y = false, z = false;
        for (int[] t : triplets) {
            x |= t[0] == target[0];
            y |= t[1] == target[1];
            z |= t[2] == target[2];
        }
        return x && y && z;
    }
}
