class Solution {
    public void reorderList(ListNode head) {
        ListNode cur = head;
        while (cur != null && cur.next != null && cur.next.next != null) {
            ListNode prev = cur;
            while (prev.next.next != null) prev = prev.next;
            ListNode last = prev.next;
            prev.next = null;
            last.next = cur.next;
            cur.next = last;
            cur = last.next;
        }
    }
}
