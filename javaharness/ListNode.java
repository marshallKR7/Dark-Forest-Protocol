public class ListNode {
    public int val;
    public ListNode next;
    public ListNode() {}
    public ListNode(int val) { this.val = val; }
    public ListNode(int val, ListNode next) { this.val = val; this.next = next; }

    public static ListNode build(int[] vals) {
        ListNode head = null, tail = null;
        for (int v : vals) {
            ListNode n = new ListNode(v);
            if (head == null) { head = tail = n; } else { tail.next = n; tail = n; }
        }
        return head;
    }

    /** Builds a list whose tail links back to index pos (-1 for no cycle). */
    public static ListNode buildCyclic(int[] vals, int pos) {
        ListNode head = build(vals);
        if (pos < 0 || head == null) return head;
        ListNode tail = head, target = head;
        while (tail.next != null) tail = tail.next;
        for (int i = 0; i < pos; i++) target = target.next;
        tail.next = target;
        return head;
    }
}
