class Solution {
    public ListNode reverseKGroup(ListNode head, int k) {
        ListNode dummy = new ListNode(0, head), groupPrev = dummy;
        while (groupPrev.next != null) {
            ListNode end = groupPrev;
            for (int i = 0; i < k && end.next != null; i++) end = end.next;
            ListNode groupNext = end.next, prev = groupNext, curr = groupPrev.next;
            while (curr != groupNext) { ListNode next = curr.next; curr.next = prev; prev = curr; curr = next; }
            ListNode first = groupPrev.next;
            groupPrev.next = end;
            groupPrev = first;
        }
        return dummy.next;
    }
}
