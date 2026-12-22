class Solution:
    def copyRandomList(self, head):
        copy = {None: None}
        c = head
        while c:
            copy[c] = Node(c.val)
            c = c.next
        c = head
        while c:
            copy[c].next = copy[c.next]
            copy[c].random = copy[c.random]
            c = c.next
        return copy[head]
