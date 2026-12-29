class Solution {
    public int[] minInterval(int[][] intervals, int[] queries) {
        int[] out = new int[queries.length];
        for (int j = 0; j < queries.length; j++) {
            int best = -1;
            for (int[] iv : intervals)
                if (iv[0] <= queries[j] && queries[j] <= iv[1]) {
                    int size = iv[1] - iv[0] + 1;
                    if (best == -1 || size < best) best = size;
                }
            out[j] = best;
        }
        return out;
    }
}
