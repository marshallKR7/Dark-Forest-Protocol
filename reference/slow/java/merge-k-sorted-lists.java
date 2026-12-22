class Solution {
    public ListNode mergeKLists(ListNode[] lists) {
        ListNode acc = null;
        for (ListNode l : lists) acc = merge(acc, l);
        return acc;
    }

    private ListNode merge(ListNode a, ListNode b) {
        ListNode dummy = new ListNode(), tail = dummy;
        while (a != null && b != null) {
            if (a.val <= b.val) { tail.next = a; a = a.next; } else { tail.next = b; b = b.next; }
            tail = tail.next;
        }
        tail.next = a != null ? a : b;
        return dummy.next;
    }
}
