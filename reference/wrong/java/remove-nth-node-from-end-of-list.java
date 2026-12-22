class Solution {
    public ListNode removeNthFromEnd(ListNode head, int n) {
        ListNode dummy = new ListNode(0, head), prev = dummy;
        for (int i = 1; i < n; i++) prev = prev.next;
        prev.next = prev.next.next;
        return dummy.next;
    }
}
