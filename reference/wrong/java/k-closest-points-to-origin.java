import java.util.*;

class Solution {
    public int[][] kClosest(int[][] points, int k) {
        int[][] copy = points.clone();
        Arrays.sort(copy, Comparator.comparingInt(p -> Math.abs(p[0]) + Math.abs(p[1])));
        return Arrays.copyOf(copy, k);
    }
}
