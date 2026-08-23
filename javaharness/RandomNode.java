/** Copy List With Random Pointer's node. */
public class RandomNode {
    public int val;
    public RandomNode next, random;
    public RandomNode(int val) { this.val = val; }

    /** pairs[i] = {val, randomIndex} with randomIndex -1 for null. */
    public static RandomNode build(int[][] pairs) {
        if (pairs.length == 0) return null;
        RandomNode[] nodes = new RandomNode[pairs.length];
        for (int i = 0; i < pairs.length; i++) nodes[i] = new RandomNode(pairs[i][0]);
        for (int i = 0; i < pairs.length; i++) {
            if (i + 1 < pairs.length) nodes[i].next = nodes[i + 1];
            int r = pairs[i][1];
            nodes[i].random = (r < 0) ? null : nodes[r];
        }
        return nodes[0];
    }

    public static void poison(RandomNode head) {
        for (RandomNode c = head; c != null; c = c.next) c.val = -c.val;
    }
}
