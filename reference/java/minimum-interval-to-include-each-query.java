import java.util.*;

class Solution {
    public int[] minInterval(int[][] intervals, int[] queries) {
        int[][] iv = intervals.clone();
        Arrays.sort(iv, (x, y) -> Integer.compare(x[0], y[0]));
        Integer[] order = new Integer[queries.length];
        for (int j = 0; j < order.length; j++) order[j] = j;
        Arrays.sort(order, (x, y) -> Integer.compare(queries[x], queries[y]));
        PriorityQueue<int[]> heap = new PriorityQueue<>((x, y) -> Integer.compare(x[0], y[0]));
        int[] out = new int[queries.length];
        int i = 0;
        for (int j : order) {
            int q = queries[j];
            while (i < iv.length && iv[i][0] <= q) {
                heap.add(new int[]{iv[i][1] - iv[i][0] + 1, iv[i][1]});
                i++;
            }
            while (!heap.isEmpty() && heap.peek()[1] < q) heap.poll();
            out[j] = heap.isEmpty() ? -1 : heap.peek()[0];
        }
        return out;
    }
}
