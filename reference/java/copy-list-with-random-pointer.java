import java.util.*;

class Solution {
    public Node copyRandomList(Node head) {
        Map<Node, Node> copy = new HashMap<>();
        for (Node c = head; c != null; c = c.next) copy.put(c, new Node(c.val));
        for (Node c = head; c != null; c = c.next) {
            copy.get(c).next = copy.get(c.next);
            copy.get(c).random = copy.get(c.random);
        }
        return copy.get(head);
    }
}
