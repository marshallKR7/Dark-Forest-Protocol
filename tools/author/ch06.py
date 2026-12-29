#!/usr/bin/env python3
"""Chapter 6 — THE CHAIN OF COMMAND, all 11 missions.

Every large expectation is computed by a helper, and each helper is first
cross-checked against an independent formulation on random small inputs.
Slow fixtures only where an O(n^2) approach genuinely separates at LeetCode
sizes (Reorder List, Find the Duplicate, LRU Cache, Merge K Lists).
"""
import heapq
import random
import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(6)


# ----------------------------------------------------- expectation helpers

def reorder(v):
    out, i, j = [], 0, len(v) - 1
    while i <= j:
        out.append(v[i])
        if i != j:
            out.append(v[j])
        i, j = i + 1, j - 1
    return out


def reorder_brute(v):
    v, out = list(v), []
    while v:
        out.append(v.pop(0))
        if v:
            out.append(v.pop())
    return out


def remove_nth(v, n):
    return v[:len(v) - n] + v[len(v) - n + 1:]


def add_lists(a, b):
    x = int("".join(map(str, reversed(a))))
    y = int("".join(map(str, reversed(b))))
    return [int(c) for c in reversed(str(x + y))]


def add_lists_digits(a, b):
    out, carry, i = [], 0, 0
    while i < len(a) or i < len(b) or carry:
        s = carry + (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
        out.append(s % 10)
        carry = s // 10
        i += 1
    return out


def rev_k(v, k):
    out = []
    for i in range(0, len(v), k):
        chunk = v[i:i + k]
        out += chunk[::-1] if len(chunk) == k else chunk
    return out


def rev_k_brute(v, k):
    v, out = list(v), []
    while len(v) >= k:
        out += list(reversed(v[:k]))
        v = v[k:]
    return out + v


def lru_sim(ops, args):
    cache, out, cap = OrderedDict(), [], 0
    for op, a in zip(ops, args):
        if op == "LRUCache":
            cap = a[0]
            out.append(None)
        elif op == "get":
            if a[0] in cache:
                cache.move_to_end(a[0])
                out.append(cache[a[0]])
            else:
                out.append(-1)
        else:
            if a[0] in cache:
                cache.move_to_end(a[0])
            cache[a[0]] = a[1]
            if len(cache) > cap:
                cache.popitem(last=False)
            out.append(None)
    return out


def lru_naive(ops, args):
    """Independent: an explicit recency list, oldest first."""
    order, vals, out, cap = [], {}, [], 0
    for op, a in zip(ops, args):
        if op == "LRUCache":
            cap = a[0]
            out.append(None)
        elif op == "get":
            if a[0] in vals:
                order.remove(a[0])
                order.append(a[0])
                out.append(vals[a[0]])
            else:
                out.append(-1)
        else:
            if a[0] in vals:
                order.remove(a[0])
            elif len(vals) == cap:
                del vals[order.pop(0)]
            order.append(a[0])
            vals[a[0]] = a[1]
            out.append(None)
    return out


def lru_case(n_ops, cap, key_span, get_ratio=0.5):
    ops, args = ["LRUCache"], [[cap]]
    for _ in range(n_ops):
        if rng.random() < get_ratio:
            ops.append("get")
            args.append([rng.randint(0, key_span)])
        else:
            ops.append("put")
            args.append([rng.randint(0, key_span), rng.randint(0, 100000)])
    return {"ops": ops, "args": args, "out": lru_sim(ops, args)}


def dup_perm(n, dup_at_end=True):
    """n+1 values in [1, n], one value repeated once; the pair sits at the end."""
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    return perm + [perm[-1]] if dup_at_end else perm + [perm[0]]


for _ in range(300):
    v = [rng.randint(1, 9) for _ in range(rng.randint(1, 9))]
    assert reorder(v) == reorder_brute(v), v
    k = rng.randint(1, len(v))
    assert rev_k(v, k) == rev_k_brute(v, k), (v, k)
    a = [rng.randint(0, 9) for _ in range(rng.randint(1, 6))]
    b = [rng.randint(0, 9) for _ in range(rng.randint(1, 6))]
    if a[-1] == 0 and len(a) > 1:
        a[-1] = 1
    if b[-1] == 0 and len(b) > 1:
        b[-1] = 1
    assert add_lists(a, b) == add_lists_digits(a, b), (a, b)
    c = lru_case(40, rng.randint(1, 4), 8)
    assert c["out"] == lru_naive(["LRUCache"] + c["ops"][1:], c["args"]), c

# ------------------------------------------------------------ stress inputs

REV_BIG = [rng.randint(-5000, 5000) for _ in range(5000)]
MERGE_A = sorted(rng.randint(-100, 100) for _ in range(50))
MERGE_B = sorted(rng.randint(-100, 100) for _ in range(50))
REORDER_BIG = [rng.randint(1, 1000) for _ in range(50000)]
RANDOM_BIG = [[rng.randint(-10000, 10000), (None if rng.random() < 0.2 else rng.randrange(1000))]
              for _ in range(1000)]
ADD_A = [rng.randint(0, 9) for _ in range(99)] + [7]
ADD_B = [rng.randint(0, 9) for _ in range(99)] + [8]
DUP_BIG = dup_perm(100000)
DUP_MANY = list(range(1, 50001)) + [77777] * 50001
MERGEK_SINGLES = [[i] for i in range(10000)]
MERGEK_WIDE = [sorted(rng.randint(-10000, 10000) for _ in range(500)) for _ in range(20)]
REVK_BIG = [i % 1001 for i in range(5000)]



MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "reverse-linked-list",
 "limits": {"head.length": [0, 5000], "head[i]": [-5000, 5000]},
 "story": {
   "title": "Trace It Backwards",
   "brief": "<p>Your report did not travel to the director directly. It went through a "
            "chain of relays, and each relay knows exactly one thing: where to send the "
            "report next. Nobody holds the whole route.</p>"
            "<p>To find where the paragraph vanished you need to walk the chain from the far "
            "end back to yourself — but every link only points forward. Turn the chain "
            "around, in place, one link at a time.</p>",
   "directive": "Reverse the singly linked list and return the new head.",
   "reward": "Reversed, the chain has eleven links. The last relay before the report "
             "reached you again was your own director's terminal — logged in from a "
             "building she was not in that day."
 },
 "spec": {
   "statement": "<p>Given the <code>head</code> of a singly linked list, reverse the list "
                "and return the reversed list's head.</p>",
   "examples": [
     {"input": "head = [1,2,3,4,5]", "output": "[5,4,3,2,1]", "explain": None},
     {"input": "head = [1,2]", "output": "[2,1]", "explain": None},
     {"input": "head = []", "output": "[]", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 5000", "-5000 <= Node.val <= 5000"],
 },
 "starters": {
   "java": "/**\n * Definition for singly-linked list.\n * public class ListNode {\n *     int val;\n *     ListNode next;\n *     ListNode() {}\n *     ListNode(int val) { this.val = val; }\n *     ListNode(int val, ListNode next) { this.val = val; this.next = next; }\n * }\n */\nclass Solution {\n    public ListNode reverseList(ListNode head) {\n        \n    }\n}",
   "python": "# class ListNode:\n#     def __init__(self, val=0, next=None):\n#         self.val = val\n#         self.next = next\n\nclass Solution:\n    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "reverseList",
   "args": ["head"], "arg_types": {"head": "linked"}, "ret": "linked",
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"head": v}, "out": v[::-1], **({"visible": True} if vis else {})}
   for v, vis in [([1, 2, 3, 4, 5], True), ([1, 2], True), ([], True), ([7], False),
                  ([-5000, 5000, 0], False), ([3, 3, 3], False), (REV_BIG, False)]
 ],
 "hints": [
   "Each node only knows its successor. To reverse, every node's next pointer has to be "
   "pointed at its predecessor — which it does not know about, so you must carry it along.",
   "Walk the list with two references: prev (starts as null) and curr. At each node, "
   "remember curr.next before you overwrite it, point curr.next at prev, then step both "
   "forward.",
   "while (curr != null) { next = curr.next; curr.next = prev; prev = curr; curr = next; } "
   "and return prev — not the old head, which is now the tail. O(n) time, O(1) space. The "
   "recursive version is shorter but uses O(n) stack.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "linked-list",
 "viz_input": {"head": [1, 2, 3, 4, 5]},
 "reference": {
   "java": """class Solution {
    public ListNode reverseList(ListNode head) {
        ListNode prev = null, curr = head;
        while (curr != null) {
            ListNode next = curr.next;
            curr.next = prev;
            prev = curr;
            curr = next;
        }
        return prev;
    }
}""",
   "python": """class Solution:
    def reverseList(self, head):
        prev, curr = None, head
        while curr:
            curr.next, prev, curr = prev, curr, curr.next
        return prev""",
 },
 "wrong": {
   "note": "Reverses the pointers but returns the old head, which is now the tail.",
   "java": """class Solution {
    public ListNode reverseList(ListNode head) {
        ListNode prev = null, curr = head;
        while (curr != null) {
            ListNode next = curr.next;
            curr.next = prev;
            prev = curr;
            curr = next;
        }
        return head;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "merge-two-sorted-lists",
 "limits": {"list1.length": [0, 50], "list2.length": [0, 50],
            "list1[i]": [-100, 100], "list2[i]": [-100, 100]},
 "story": {
   "title": "Two Logs",
   "brief": "<p>Your director's outbound log and the next relay's inbound log. Each is "
            "already sorted by time. Interleaved into one timeline they should tell one "
            "continuous story: sent, received, sent, received.</p>"
            "<p>Splice them together — by relinking the entries you already have, not by "
            "copying them into something new.</p>",
   "directive": "Merge two sorted linked lists into one sorted list.",
   "reward": "Merged, the timeline has a hole: for four minutes the report exists in "
             "neither log. Not sent, not received. In transit — and something in transit "
             "for four minutes on a fibre link is being read."
 },
 "spec": {
   "statement": "<p>You are given the heads of two sorted linked lists <code>list1</code> "
                "and <code>list2</code>.</p>"
                "<p>Merge them into one <strong>sorted</strong> list by splicing together "
                "their nodes, and return the head of the merged list.</p>",
   "examples": [
     {"input": "list1 = [1,2,4], list2 = [1,3,4]", "output": "[1,1,2,3,4,4]", "explain": None},
     {"input": "list1 = [], list2 = []", "output": "[]", "explain": None},
     {"input": "list1 = [], list2 = [0]", "output": "[0]", "explain": None},
   ],
   "constraints": ["0 <= length of each list <= 50", "-100 <= Node.val <= 100",
                   "both lists are sorted in non-decreasing order"],
 },
 "starters": {
   "java": "class Solution {\n    public ListNode mergeTwoLists(ListNode list1, ListNode list2) {\n        \n    }\n}",
   "python": "class Solution:\n    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "mergeTwoLists",
   "args": ["list1", "list2"], "arg_types": {"list1": "linked", "list2": "linked"},
   "ret": "linked", "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"list1": a, "list2": b}, "out": sorted(a + b), **({"visible": True} if vis else {})}
   for a, b, vis in [([1, 2, 4], [1, 3, 4], True), ([], [], True), ([], [0], True),
                     ([5], [1, 2, 3], False), ([1, 2, 3], [], False),
                     ([-100, 0, 100], [-100, 0, 100], False), ([2], [1], False),
                     (MERGE_A, MERGE_B, False)]
 ],
 "hints": [
   "At every step the next node of the merged list is simply the smaller of the two "
   "current heads.",
   "A dummy node in front of the result means you never have to special-case 'is this the "
   "first node?'. Keep a tail pointer and append the smaller head each time.",
   "Loop while BOTH lists still have nodes; then, because each list is already sorted, "
   "attach whatever remains of the non-empty one in a single step: tail.next = l1 != null ? "
   "l1 : l2. Forgetting that leftover is the usual bug. Return dummy.next.",
 ],
 "complexity": {"time": "O(n + m)", "space": "O(1)"},
 "viz": "linked-list", "viz_input": {"mode": "merge", "l1": [1, 2, 4, 9], "l2": [1, 3, 4]},
 "reference": {
   "java": """class Solution {
    public ListNode mergeTwoLists(ListNode list1, ListNode list2) {
        ListNode dummy = new ListNode(), tail = dummy;
        while (list1 != null && list2 != null) {
            if (list1.val <= list2.val) {
                tail.next = list1;
                list1 = list1.next;
            } else {
                tail.next = list2;
                list2 = list2.next;
            }
            tail = tail.next;
        }
        tail.next = list1 != null ? list1 : list2;
        return dummy.next;
    }
}""",
   "python": """class Solution:
    def mergeTwoLists(self, list1, list2):
        dummy = tail = ListNode()
        while list1 and list2:
            if list1.val <= list2.val:
                tail.next, list1 = list1, list1.next
            else:
                tail.next, list2 = list2, list2.next
            tail = tail.next
        tail.next = list1 or list2
        return dummy.next""",
 },
 "wrong": {
   "note": "Stops when either list runs out and never attaches the leftover nodes.",
   "java": """class Solution {
    public ListNode mergeTwoLists(ListNode list1, ListNode list2) {
        ListNode dummy = new ListNode(), tail = dummy;
        while (list1 != null && list2 != null) {
            if (list1.val <= list2.val) { tail.next = list1; list1 = list1.next; }
            else { tail.next = list2; list2 = list2.next; }
            tail = tail.next;
        }
        tail.next = null;
        return dummy.next;
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "linked-list-cycle",
 "story": {
   "title": "The Loop",
   "brief": "<p>A chain of command is supposed to end: the last link reports to no one. "
            "If somewhere a link forwards to someone <em>upstream</em> of itself, the chain "
            "becomes a loop — and whoever sits on the loop sees every message twice, once "
            "on the way down and once on the way back.</p>"
            "<p>That is a Wallbreaker's position. You cannot mark the relays you have "
            "visited; the relays are watched. Find out whether the chain loops using only "
            "two observers.</p>",
   "directive": "Return true if the list contains a cycle. O(1) extra memory.",
   "reward": "It loops. The seventh relay forwards back to the third, and the third and the "
             "seventh are the same terminal under two names. Someone receives their own "
             "forwards — and edits them on the second pass."
 },
 "spec": {
   "statement": "<p>Given <code>head</code>, the head of a linked list, determine whether "
                "it contains a cycle — some node that can be reached again by continuously "
                "following <code>next</code>.</p>"
                "<p>Internally, <code>pos</code> is the index of the node the tail's "
                "<code>next</code> points to (<code>-1</code> for no cycle). <code>pos</code> "
                "is <strong>not</strong> passed to your function; it only describes the "
                "test input.</p>"
                "<p>Return <code>true</code> if there is a cycle, otherwise "
                "<code>false</code>. Can you do it with <strong>O(1)</strong> memory?</p>",
   "examples": [
     {"input": "head = [3,2,0,-4], pos = 1", "output": "true",
      "explain": "The tail links back to the node at index 1."},
     {"input": "head = [1,2], pos = 0", "output": "true", "explain": None},
     {"input": "head = [1], pos = -1", "output": "false", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 10^4", "-10^5 <= Node.val <= 10^5",
                   "pos is -1 or a valid index"],
 },
 "starters": {
   "java": "class Solution {\n    public boolean hasCycle(ListNode head) {\n        \n    }\n}",
   "python": "class Solution:\n    def hasCycle(self, head: Optional[ListNode]) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "hasCycle",
   "args": ["head"], "arg_types": {"head": "linked_cyclic"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"head": {"vals": v, "pos": p}}, "out": p >= 0, **({"visible": True} if vis else {})}
   for v, p, vis in [([3, 2, 0, -4], 1, True), ([1, 2], 0, True), ([1], -1, True),
                     ([], -1, False), ([1], 0, False), ([1, 2, 3], -1, False),
                     ([1, 2, 3, 4], 3, False), (list(range(10000)), -1, False),
                     (list(range(10000)), 0, False), (list(range(10000)), 9999, False)]
 ],
 "hints": [
   "A HashSet of visited nodes answers the question in O(n) time — but also O(n) memory. "
   "The challenge is to do it without remembering where you have been.",
   "Send two runners down the list at different speeds. If there is no cycle, the fast one "
   "falls off the end. If there is, it laps the slow one inside the loop and they must "
   "meet.",
   "Floyd's tortoise and hare: slow moves 1, fast moves 2; return true the moment they "
   "reference the same node. Check fast != null && fast.next != null before each step. "
   "Inside the cycle the gap between them shrinks by exactly one node per step, so they "
   "cannot jump past each other. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "linked-list",
 "viz_input": {"head": {"vals": [3, 2, 0, -4, 7, 5], "pos": 2}},
 "reference": {
   "java": """class Solution {
    public boolean hasCycle(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) return true;
        }
        return false;
    }
}""",
   "python": """class Solution:
    def hasCycle(self, head):
        slow = fast = head
        while fast and fast.next:
            slow, fast = slow.next, fast.next.next
            if slow is fast:
                return True
        return False""",
 },
 "wrong": {
   "note": "Moves both runners one step, so they are equal after the first move and any "
           "list of two or more nodes 'has a cycle'.",
   "java": """class Solution {
    public boolean hasCycle(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next;
            if (slow == fast) return true;
        }
        return false;
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "reorder-list",
 "limits": {"head.length": [1, 50000], "head[i]": [1, 1000]},
 "story": {
   "title": "Cross-Verification",
   "brief": "<p>Counter-intelligence wants the chain re-sequenced so that every relay is "
            "checked by the relay farthest from it: first, last, second, second-to-last, "
            "and so on inward. A relay that edits a message cannot also be the one that "
            "verifies it.</p>"
            "<p>The chain must be rewired in place — the relays themselves cannot be "
            "replaced, only re-pointed.</p>",
   "directive": "Reorder L0→L1→…→Ln into L0→Ln→L1→Ln-1→… in place.",
   "reward": "Cross-verified, the chain throws one mismatch: relay three's verifier is "
             "relay seven, and they sign with the same key. One person, two positions — "
             "and both positions were created the week after Red Coast was declassified."
 },
 "spec": {
   "statement": "<p>You are given the head of a singly linked list "
                "<code>L0 → L1 → … → Ln-1 → Ln</code>.</p>"
                "<p>Reorder it to <code>L0 → Ln → L1 → Ln-1 → L2 → Ln-2 → …</code>.</p>"
                "<p>You may not modify the values in the nodes — only the nodes themselves "
                "may be relinked. The function returns nothing; the list is rearranged in "
                "place.</p>",
   "examples": [
     {"input": "head = [1,2,3,4]", "output": "[1,4,2,3]", "explain": None},
     {"input": "head = [1,2,3,4,5]", "output": "[1,5,2,4,3]", "explain": None},
   ],
   "constraints": ["1 <= number of nodes <= 5 * 10^4", "1 <= Node.val <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public void reorderList(ListNode head) {\n        \n    }\n}",
   "python": "class Solution:\n    def reorderList(self, head: Optional[ListNode]) -> None:\n        \"\"\"\n        Do not return anything, modify head in-place instead.\n        \"\"\"\n        pass",
 },
 "judge": {
   "kind": "inplace", "entry": "reorderList", "inplace_arg": 0,
   "args": ["head"], "arg_types": {"head": "linked"}, "ret": "linked",
   "compare": "exact", "timeout": {"java": 8, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"head": v}, "out": reorder(v), **({"visible": True} if vis else {})}
   for v, vis in [([1, 2, 3, 4], True), ([1, 2, 3, 4, 5], True), ([1], False), ([1, 2], False),
                  ([1, 2, 3], False), ([7, 7, 7, 7, 7, 7], False), (REORDER_BIG, False)]
 ],
 "hints": [
   "The new order takes alternately from the front and the back. A singly linked list can "
   "only be walked forwards — so the back half needs to be made walkable from its end.",
   "Three steps: find the middle (slow/fast pointers), reverse the second half, then merge "
   "the two halves by alternating nodes.",
   "Cut the list at the middle (slow.next = null) so the halves do not stay joined, reverse "
   "the second half, then weave: a.next = b; b.next = aNext; advance both. Copying nodes "
   "into an array also works (O(n) space). Repeatedly walking to the tail is O(n^2) and is "
   "what the 50,000-node case is there for.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "linked-list", "viz_input": {"mode": "reorder", "head": [1, 2, 3, 4, 5, 6, 7]},
 "reference": {
   "java": """class Solution {
    public void reorderList(ListNode head) {
        if (head == null || head.next == null) return;
        ListNode slow = head, fast = head;
        while (fast.next != null && fast.next.next != null) {
            slow = slow.next;
            fast = fast.next.next;
        }
        ListNode prev = null, curr = slow.next;
        slow.next = null;
        while (curr != null) {
            ListNode next = curr.next;
            curr.next = prev;
            prev = curr;
            curr = next;
        }
        ListNode a = head, b = prev;
        while (b != null) {
            ListNode aNext = a.next, bNext = b.next;
            a.next = b;
            b.next = aNext;
            a = aNext;
            b = bNext;
        }
    }
}""",
   "python": """class Solution:
    def reorderList(self, head):
        if not head or not head.next:
            return
        slow = fast = head
        while fast.next and fast.next.next:
            slow, fast = slow.next, fast.next.next
        prev, curr = None, slow.next
        slow.next = None
        while curr:
            curr.next, prev, curr = prev, curr, curr.next
        a, b = head, prev
        while b:
            a_next, b_next = a.next, b.next
            a.next, b.next = b, a_next
            a, b = a_next, b_next""",
 },
 "wrong": {
   "note": "Reverses the second half but appends it instead of weaving it in: "
           "[1,2,3,4] becomes [1,2,4,3].",
   "java": """class Solution {
    public void reorderList(ListNode head) {
        if (head == null || head.next == null) return;
        ListNode slow = head, fast = head;
        while (fast.next != null && fast.next.next != null) { slow = slow.next; fast = fast.next.next; }
        ListNode prev = null, curr = slow.next;
        slow.next = null;
        while (curr != null) { ListNode next = curr.next; curr.next = prev; prev = curr; curr = next; }
        slow.next = prev;
    }
}""",
 },
 "slow": {
   "note": "Correct, but walks to the second-to-last node for every swap: O(n^2).",
   "java": """class Solution {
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
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "remove-nth-node-from-end-of-list",
 "limits": {"head.length": [1, 30], "head[i]": [0, 100], "n": [1, 30]},
 "story": {
   "title": "Cut the Link",
   "brief": "<p>You know which relay is compromised by its position: n links from the end "
            "of the chain. Route around it — cut it out, so its predecessor forwards "
            "straight to its successor.</p>"
            "<p>The chain is long and walking it is noticed. Do it in one pass, without "
            "measuring the chain first.</p>",
   "directive": "Remove the nth node from the end of the list; return the head.",
   "reward": "Routed around. For the first time in four months a report reaches the "
             "director intact — and she reads the missing paragraph, goes very still, and "
             "asks you to close the door."
 },
 "spec": {
   "statement": "<p>Given the <code>head</code> of a linked list, remove the "
                "<code>n</code><sup>th</sup> node from the <strong>end</strong> of the list "
                "and return its head.</p>"
                "<p>Follow-up: can you do it in one pass?</p>",
   "examples": [
     {"input": "head = [1,2,3,4,5], n = 2", "output": "[1,2,3,5]", "explain": None},
     {"input": "head = [1], n = 1", "output": "[]", "explain": None},
     {"input": "head = [1,2], n = 1", "output": "[1]", "explain": None},
   ],
   "constraints": ["1 <= sz <= 30 (sz = number of nodes)", "0 <= Node.val <= 100",
                   "1 <= n <= sz"],
 },
 "starters": {
   "java": "class Solution {\n    public ListNode removeNthFromEnd(ListNode head, int n) {\n        \n    }\n}",
   "python": "class Solution:\n    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "removeNthFromEnd",
   "args": ["head", "n"], "arg_types": {"head": "linked", "n": "int"}, "ret": "linked",
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"head": v, "n": n}, "out": remove_nth(v, n), **({"visible": True} if vis else {})}
   for v, n, vis in [([1, 2, 3, 4, 5], 2, True), ([1], 1, True), ([1, 2], 1, True),
                     ([1, 2], 2, False), ([1, 2, 3], 3, False), ([1, 2, 3], 1, False),
                     (list(range(30)), 30, False), (list(range(30)), 15, False)]
 ],
 "hints": [
   "Two passes is easy: count the length, then walk to node length - n. To do it in one "
   "pass you need a way to know you are n nodes from the end without knowing the end.",
   "Keep two pointers n nodes apart. When the leading one hits the end, the trailing one is "
   "sitting just before the node to remove.",
   "Start both at a dummy node placed before head, move 'fast' n + 1 steps, then move both "
   "until fast is null; now slow.next is the target: slow.next = slow.next.next. The dummy is "
   "what makes removing the head itself (n == length) work without a special case.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "linked-list", "viz_input": {"mode": "nth", "head": [1, 2, 3, 4, 5], "n": 2},
 "reference": {
   "java": """class Solution {
    public ListNode removeNthFromEnd(ListNode head, int n) {
        ListNode dummy = new ListNode(0, head), fast = dummy, slow = dummy;
        for (int i = 0; i <= n; i++) fast = fast.next;
        while (fast != null) {
            fast = fast.next;
            slow = slow.next;
        }
        slow.next = slow.next.next;
        return dummy.next;
    }
}""",
   "python": """class Solution:
    def removeNthFromEnd(self, head, n):
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n + 1):
            fast = fast.next
        while fast:
            fast, slow = fast.next, slow.next
        slow.next = slow.next.next
        return dummy.next""",
 },
 "wrong": {
   "note": "Counts n from the start instead of the end: [1,2,3,4,5], n = 2 removes 2.",
   "java": """class Solution {
    public ListNode removeNthFromEnd(ListNode head, int n) {
        ListNode dummy = new ListNode(0, head), prev = dummy;
        for (int i = 1; i < n; i++) prev = prev.next;
        prev.next = prev.next.next;
        return dummy.next;
    }
}""",
 },
},

# ------------------------------------------------------------------ 6
{
 "id": "copy-list-with-random-pointer",
 "limits": {"head.length": [0, 1000], "head[i]": [-10000, 10000]},
 "story": {
   "title": "Provenance",
   "brief": "<p>Each report in the chain carries two pointers: the next report in "
            "sequence, and a provenance pointer to whichever report it was derived from — "
            "anywhere in the chain, or nowhere.</p>"
            "<p>Before anyone else touches them, you need a complete copy for the archive: "
            "new reports, with every next and every provenance pointer reproduced — but "
            "pointing <em>into the copy</em>. A single pointer back into the originals "
            "contaminates the evidence, and the originals are about to be destroyed.</p>",
   "directive": "Deep-copy a list whose nodes have next and random pointers.",
   "reward": "The copy is clean. Its provenance pointers say the missing paragraph was "
             "derived from a document numbered PDC/0001 — the first document the Council "
             "ever produced, older than the Council itself."
 },
 "spec": {
   "statement": "<p>A linked list of length <code>n</code> is given where each node has an "
                "extra <code>random</code> pointer, which may point to any node in the list "
                "or <code>null</code>.</p>"
                "<p>Construct a <strong>deep copy</strong>: exactly <code>n</code> brand new "
                "nodes, each with the same value as its original, whose <code>next</code> "
                "and <code>random</code> pointers point to the <em>new</em> nodes so that the "
                "copy represents the same list state. No pointer in the copy may point to a "
                "node in the original list.</p>"
                "<p>The list is shown as <code>[val, random_index]</code> pairs, where "
                "<code>random_index</code> is the index of the node <code>random</code> "
                "points to, or <code>null</code>.</p>",
   "examples": [
     {"input": "head = [[7,null],[13,0],[11,4],[10,2],[1,0]]",
      "output": "[[7,null],[13,0],[11,4],[10,2],[1,0]]", "explain": None},
     {"input": "head = [[1,1],[2,1]]", "output": "[[1,1],[2,1]]", "explain": None},
     {"input": "head = [[3,null],[3,0],[3,null]]", "output": "[[3,null],[3,0],[3,null]]",
      "explain": None},
   ],
   "constraints": ["0 <= n <= 1000", "-10^4 <= Node.val <= 10^4",
                   "Node.random is null or points to a node in the list"],
 },
 "starters": {
   "java": "/*\n// Definition for a Node.\nclass Node {\n    int val;\n    Node next;\n    Node random;\n\n    public Node(int val) {\n        this.val = val;\n        this.next = null;\n        this.random = null;\n    }\n}\n*/\n\nclass Solution {\n    public Node copyRandomList(Node head) {\n        \n    }\n}",
   "python": "\"\"\"\n# Definition for a Node.\nclass Node:\n    def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):\n        self.val = int(x)\n        self.next = next\n        self.random = random\n\"\"\"\n\nclass Solution:\n    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "copyRandomList",
   "args": ["head"], "arg_types": {"head": "random_list"}, "ret": "random_list",
   "node_class": "random", "alias_probe": "random_list",
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"head": v}, "out": v, **({"visible": True} if vis else {})}
   for v, vis in [([[7, None], [13, 0], [11, 4], [10, 2], [1, 0]], True),
                  ([[1, 1], [2, 1]], True), ([[3, None], [3, 0], [3, None]], True),
                  ([], False), ([[5, 0]], False), ([[1, None], [2, None]], False),
                  ([[i, 9 - i] for i in range(10)], False), (RANDOM_BIG, False)]
 ],
 "hints": [
   "A random pointer can point forwards, so when you copy a node its random target may not "
   "have been copied yet. Separate 'create every copy' from 'wire every pointer'.",
   "Pass one: create a copy of every node and record original → copy in a hash map. Pass "
   "two: copy.next = map[orig.next] and copy.random = map[orig.random].",
   "The map version is O(n) space. The O(1)-space version weaves each copy directly after "
   "its original (A → A' → B → B'), sets A'.random = A.random.next, then unweaves the two "
   "lists. Either way the classic bug is copy.random = orig.random — that points the copy "
   "back into the original, which the judge checks for.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "linked-list", "viz_input": {"mode": "random", "nodes": [[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]},
 "reference": {
   "java": """import java.util.*;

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
}""",
   "python": """class Solution:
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
        return copy[head]""",
 },
 "wrong": {
   "note": "Returns the original list instead of a copy.",
   "java": """class Solution {
    public Node copyRandomList(Node head) {
        return head;
    }
}""",
 },
},

# ------------------------------------------------------------------ 7
{
 "id": "add-two-numbers",
 "limits": {"l1.length": [1, 100], "l2.length": [1, 100], "l1[i]": [0, 9], "l2[i]": [0, 9]},
 "story": {
   "title": "Two Halves of a Name",
   "brief": "<p>Personnel numbers in the old archive were split for safety: two digit "
            "chains, each stored least significant digit first, filed in different "
            "buildings. Added together they give the real number.</p>"
            "<p>The numbers are too long for any register you are allowed to use. Add them "
            "the way you were taught as a child — digit by digit, carrying.</p>",
   "directive": "Add two numbers stored as reversed digit lists; return the sum as a list.",
   "reward": "The sum is a valid personnel number. It belongs to a radio engineer recorded "
             "as killed in a fire at a signals facility in 1971 — six weeks before the "
             "first reply reached Trisolaris."
 },
 "spec": {
   "statement": "<p>You are given two non-empty linked lists representing two non-negative "
                "integers. The digits are stored in <strong>reverse order</strong>, one "
                "digit per node.</p>"
                "<p>Add the two numbers and return the sum as a linked list in the same "
                "reversed form. The numbers have no leading zeros, except the number 0 "
                "itself.</p>",
   "examples": [
     {"input": "l1 = [2,4,3], l2 = [5,6,4]", "output": "[7,0,8]",
      "explain": "342 + 465 = 807."},
     {"input": "l1 = [0], l2 = [0]", "output": "[0]", "explain": None},
     {"input": "l1 = [9,9,9,9,9,9,9], l2 = [9,9,9,9]", "output": "[8,9,9,9,0,0,0,1]",
      "explain": None},
   ],
   "constraints": ["1 <= nodes in each list <= 100", "0 <= Node.val <= 9",
                   "no leading zeros except the number 0 itself"],
 },
 "starters": {
   "java": "class Solution {\n    public ListNode addTwoNumbers(ListNode l1, ListNode l2) {\n        \n    }\n}",
   "python": "class Solution:\n    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "addTwoNumbers",
   "args": ["l1", "l2"], "arg_types": {"l1": "linked", "l2": "linked"}, "ret": "linked",
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"l1": a, "l2": b}, "out": add_lists(a, b), **({"visible": True} if vis else {})}
   for a, b, vis in [([2, 4, 3], [5, 6, 4], True), ([0], [0], True),
                     ([9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9], True), ([5], [5], False),
                     ([1, 8], [0], False), ([0], [7, 3], False), ([9] * 100, [1], False),
                     (ADD_A, ADD_B, False)]
 ],
 "hints": [
   "Because the digits are stored least significant first, you can add them in the order "
   "you walk the lists — exactly like column addition by hand.",
   "Walk both lists together, add the two digits plus a carry, emit sum % 10 as the next "
   "node and carry sum / 10. A missing node just contributes 0.",
   "Loop while l1 != null || l2 != null || carry != 0 — the carry condition is what "
   "produces the extra leading 1 in 5 + 5 = 10. Converting to a built-in integer fails "
   "beyond 18 digits in Java; these numbers have up to 100.",
 ],
 "complexity": {"time": "O(max(m, n))", "space": "O(1)"},
 "viz": "linked-list", "viz_input": {"mode": "add", "l1": [2, 4, 9], "l2": [5, 6, 4, 9]},
 "reference": {
   "java": """class Solution {
    public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
        ListNode dummy = new ListNode(), tail = dummy;
        int carry = 0;
        while (l1 != null || l2 != null || carry != 0) {
            int s = carry;
            if (l1 != null) { s += l1.val; l1 = l1.next; }
            if (l2 != null) { s += l2.val; l2 = l2.next; }
            tail.next = new ListNode(s % 10);
            tail = tail.next;
            carry = s / 10;
        }
        return dummy.next;
    }
}""",
   "python": """class Solution:
    def addTwoNumbers(self, l1, l2):
        dummy = tail = ListNode()
        carry = 0
        while l1 or l2 or carry:
            s = carry
            if l1:
                s += l1.val
                l1 = l1.next
            if l2:
                s += l2.val
                l2 = l2.next
            tail.next = ListNode(s % 10)
            tail = tail.next
            carry = s // 10
        return dummy.next""",
 },
 "wrong": {
   "note": "Drops the final carry: 5 + 5 returns [0] instead of [0,1].",
   "java": """class Solution {
    public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
        ListNode dummy = new ListNode(), tail = dummy;
        int carry = 0;
        while (l1 != null || l2 != null) {
            int s = carry;
            if (l1 != null) { s += l1.val; l1 = l1.next; }
            if (l2 != null) { s += l2.val; l2 = l2.next; }
            tail.next = new ListNode(s % 10);
            tail = tail.next;
            carry = s / 10;
        }
        return dummy.next;
    }
}""",
 },
},

# ------------------------------------------------------------------ 8
{
 "id": "find-the-duplicate-number",
 "limits": {"nums.length": [2, 100001], "nums[i]": [1, 100000]},
 "story": {
   "title": "The Double Identity",
   "brief": "<p>The building's access log holds n + 1 badge swipes, each carrying an "
            "identity number between 1 and n. That is one swipe too many: by pigeonhole, "
            "some identity was used at least twice — in two places, by one dead man.</p>"
            "<p>The log is evidence. You may not reorder it, may not mark it, and the "
            "forensic terminal gives you a handful of registers, nothing more.</p>"
            "<p>Read the log as a map: every swipe points at another position.</p>",
   "directive": "Find the repeated number without modifying nums, in O(1) extra space.",
   "reward": "Identity 4471. The radio engineer who died in 1971 has badged into this "
             "building every week for fifty years — and the last swipe was eleven minutes "
             "before your report lost its paragraph."
 },
 "spec": {
   "statement": "<p>Given an array <code>nums</code> of <code>n + 1</code> integers where "
                "each integer is in the range <code>[1, n]</code>, there is exactly "
                "<strong>one</strong> repeated number (it may appear more than twice). "
                "Return it.</p>"
                "<p>You must solve it <strong>without modifying</strong> "
                "<code>nums</code> and using only constant extra space.</p>",
   "examples": [
     {"input": "nums = [1,3,4,2,2]", "output": "2", "explain": None},
     {"input": "nums = [3,1,3,4,2]", "output": "3", "explain": None},
     {"input": "nums = [3,3,3,3,3]", "output": "3",
      "explain": "The duplicate can appear many times."},
   ],
   "constraints": ["1 <= n <= 10^5", "nums.length == n + 1", "1 <= nums[i] <= n",
                   "exactly one integer appears two or more times"],
 },
 "starters": {
   "java": "class Solution {\n    public int findDuplicate(int[] nums) {\n        \n    }\n}",
   "python": "class Solution:\n    def findDuplicate(self, nums: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "findDuplicate",
   "args": ["nums"], "arg_types": {"nums": "int[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1500},
 },
 "tests": [
   {"in": {"nums": v}, "out": d, **({"visible": True} if vis else {})}
   for v, d, vis in [([1, 3, 4, 2, 2], 2, True), ([3, 1, 3, 4, 2], 3, True),
                     ([3, 3, 3, 3, 3], 3, True), ([1, 1], 1, False), ([2, 2, 2], 2, False),
                     ([2, 5, 9, 6, 9, 3, 8, 9, 7, 1], 9, False),
                     (DUP_BIG, DUP_BIG[-1], False), (DUP_MANY, 77777, False)]
 ],
 "hints": [
   "Treat the array as a function: index i points to index nums[i]. Every value is a valid "
   "index, so following pointers from index 0 never falls off — and two indices point at "
   "the duplicate value, which makes that value the entrance of a cycle.",
   "Finding the entrance of a cycle with no extra memory is Floyd's algorithm again: a slow "
   "and a fast runner meet inside the cycle; then a fresh runner from the start and the slow "
   "one, stepping together, meet exactly at the entrance.",
   "slow = nums[slow]; fast = nums[nums[fast]] until they meet. Reset slow to nums[0] and "
   "step both by one until equal — that value is the duplicate. Sorting or a HashSet solve "
   "it but break the rules; the sum formula only works if the duplicate appears exactly "
   "twice, which [3,3,3,3,3] exists to show. Brute-force pairs is O(n^2).",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "linked-list", "viz_input": {"mode": "dup", "nums": [1, 3, 4, 2, 2]},
 "reference": {
   "java": """class Solution {
    public int findDuplicate(int[] nums) {
        int slow = nums[0], fast = nums[0];
        do {
            slow = nums[slow];
            fast = nums[nums[fast]];
        } while (slow != fast);
        slow = nums[0];
        while (slow != fast) {
            slow = nums[slow];
            fast = nums[fast];
        }
        return slow;
    }
}""",
   "python": """class Solution:
    def findDuplicate(self, nums):
        slow = fast = nums[0]
        while True:
            slow, fast = nums[slow], nums[nums[fast]]
            if slow == fast:
                break
        slow = nums[0]
        while slow != fast:
            slow, fast = nums[slow], nums[fast]
        return slow""",
 },
 "wrong": {
   "note": "Uses sum(nums) - n(n+1)/2, which is only right when the duplicate appears "
           "exactly twice: [3,3,3,3,3] gives 5.",
   "java": """class Solution {
    public int findDuplicate(int[] nums) {
        long n = nums.length - 1, sum = 0;
        for (int x : nums) sum += x;
        return (int) (sum - n * (n + 1) / 2);
    }
}""",
 },
 "slow": {
   "note": "Correct O(n^2) pair comparison; the duplicate pair sits at the very end.",
   "java": """class Solution {
    public int findDuplicate(int[] nums) {
        for (int i = 0; i < nums.length; i++)
            for (int j = i + 1; j < nums.length; j++)
                if (nums[i] == nums[j]) return nums[i];
        return -1;
    }
}""",
 },
},

# ------------------------------------------------------------------ 9
{
 "id": "lru-cache",
 "story": {
   "title": "The Wallbreaker's Memory",
   "brief": "<p>A Wallbreaker's only weapon is attention: what they keep coming back to "
            "tells you what they are protecting. You are building the tool that watches.</p>"
            "<p>It is a memory with a fixed number of slots. Every time an item is read or "
            "written it becomes the most recent; when a new item arrives and the slots are "
            "full, the item untouched for longest is forgotten. Every operation has to be "
            "instant — the traffic is hundreds of thousands of items an hour.</p>",
   "directive": "Implement an LRU cache with O(1) get and put.",
   "reward": "Run against the chain's traffic, the cache shows what the editor kept "
             "refreshing for fifty years: one item, touched every week. A frequency band. "
             "The same carrier band Red Coast's first reply went out on."
 },
 "spec": {
   "statement": "<p>Design a data structure that follows the constraints of a "
                "<strong>Least Recently Used (LRU) cache</strong>.</p>"
                "<p>Implement <code>LRUCache</code>:</p>"
                "<ul>"
                "<li><code>LRUCache(int capacity)</code> initialises the cache with a "
                "positive capacity.</li>"
                "<li><code>int get(int key)</code> returns the value of <code>key</code> if "
                "it exists, otherwise <code>-1</code>.</li>"
                "<li><code>void put(int key, int value)</code> updates the value if "
                "<code>key</code> exists, otherwise inserts it. If the insert exceeds "
                "<code>capacity</code>, evict the least recently used key.</li>"
                "</ul>"
                "<p>Both <code>get</code> and <code>put</code> must run in "
                "<strong>O(1)</strong> average time. A <code>get</code> or a "
                "<code>put</code> counts as a use.</p>",
   "examples": [
     {"input": '["LRUCache","put","put","get","put","get","put","get","get","get"]\n'
               '[[2],[1,1],[2,2],[1],[3,3],[2],[4,4],[1],[3],[4]]',
      "output": "[null,null,null,1,null,-1,null,-1,3,4]",
      "explain": "get(1) makes 1 recent, so put(3) evicts 2; put(4) then evicts 1."},
   ],
   "constraints": ["1 <= capacity <= 3000", "0 <= key <= 10^4", "0 <= value <= 10^5",
                   "at most 2 * 10^5 calls to get and put"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass LRUCache {\n\n    public LRUCache(int capacity) {\n        \n    }\n\n    public int get(int key) {\n        \n    }\n\n    public void put(int key, int value) {\n        \n    }\n}",
   "python": "class LRUCache:\n\n    def __init__(self, capacity: int):\n        pass\n\n    def get(self, key: int) -> int:\n        pass\n\n    def put(self, key: int, value: int) -> None:\n        pass",
 },
 "judge": {
   "kind": "design", "design_class": "LRUCache", "void_ops": ["put"],
   "compare": "exact", "timeout": {"java": 12, "python": 12},
   "time_limit_ms": {"java": 60, "python": 3000},
 },
 "tests": [
   {"ops": ["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"],
    "args": [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]],
    "out": [None, None, None, 1, None, -1, None, -1, 3, 4], "visible": True},
   {"ops": ["LRUCache", "put", "get", "put", "get", "get"],
    "args": [[1], [2, 1], [2], [3, 2], [2], [3]],
    "out": [None, None, 1, None, -1, 2]},
   # Updating an existing key must refresh its recency, not just its value.
   {"ops": ["LRUCache", "put", "put", "put", "put", "get", "get"],
    "args": [[2], [2, 1], [1, 1], [2, 3], [4, 1], [1], [2]],
    "out": [None, None, None, None, None, -1, 3]},
   lru_case(300, 3, 8),
   lru_case(2000, 10, 30),
   # Stress: a hot key set the size of the cache, so nearly every op is a hit and
   # an O(capacity) recency scan pays on every call (measured: ~8 ms vs ~280 ms).
   lru_case(100000, 3000, 3000, get_ratio=0.5),
 ],
 "hints": [
   "You need two things at once: find any key instantly (a hash map), and know which key "
   "was used least recently, updating that order instantly on every access.",
   "Keep the keys in a doubly linked list ordered by recency, and map each key to its "
   "node. Moving a node to the front, or removing the tail, is O(1) because each node knows "
   "both neighbours.",
   "Use sentinel head and tail nodes so unlink/insert never hit null edges. On get: unlink "
   "the node and push it to the front. On put: update-and-move if present; otherwise, if "
   "full, evict tail.prev (and remove its key from the map — store the key in the node for "
   "exactly this reason), then insert. A put to an existing key is a use too. In Java, "
   "LinkedHashMap(capacity, 0.75f, true) with removeEldestEntry does all of this for you.",
 ],
 "complexity": {"time": "O(1)", "space": "O(capacity)"},
 "viz": "linked-list", "viz_input": {"mode": "lru", "capacity": 2, "ops": ["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"], "args": [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]]},
 "reference": {
   "java": """import java.util.*;

class LRUCache {
    private static final class Node {
        int key, val;
        Node prev, next;
        Node(int key, int val) { this.key = key; this.val = val; }
    }

    private final int capacity;
    private final Map<Integer, Node> map = new HashMap<>();
    private final Node head = new Node(0, 0), tail = new Node(0, 0);

    public LRUCache(int capacity) {
        this.capacity = capacity;
        head.next = tail;
        tail.prev = head;
    }

    public int get(int key) {
        Node n = map.get(key);
        if (n == null) return -1;
        unlink(n);
        pushFront(n);
        return n.val;
    }

    public void put(int key, int value) {
        Node n = map.get(key);
        if (n != null) {
            n.val = value;
            unlink(n);
            pushFront(n);
            return;
        }
        if (map.size() == capacity) {
            Node lru = tail.prev;
            unlink(lru);
            map.remove(lru.key);
        }
        n = new Node(key, value);
        map.put(key, n);
        pushFront(n);
    }

    private void unlink(Node n) {
        n.prev.next = n.next;
        n.next.prev = n.prev;
    }

    private void pushFront(Node n) {
        n.next = head.next;
        n.prev = head;
        head.next.prev = n;
        head.next = n;
    }
}""",
   "python": """from collections import OrderedDict


class LRUCache:

    def __init__(self, capacity):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)""",
 },
 "wrong": {
   "note": "Evicts in insertion order (FIFO): a get never refreshes recency, so the "
           "example evicts 1 instead of 2.",
   "java": """import java.util.*;

class LRUCache {
    private final int capacity;
    private final LinkedHashMap<Integer, Integer> map = new LinkedHashMap<>();

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public int get(int key) {
        return map.getOrDefault(key, -1);
    }

    public void put(int key, int value) {
        if (!map.containsKey(key) && map.size() == capacity) {
            map.remove(map.keySet().iterator().next());
        }
        map.put(key, value);
    }
}""",
 },
 "slow": {
   "note": "Correct LRU, but finds a key's place in the recency list by linear search: "
           "O(capacity) per operation.",
   "java": """import java.util.*;

class LRUCache {
    private final int capacity;
    private final Map<Integer, Integer> map = new HashMap<>();
    private final LinkedList<Integer> order = new LinkedList<>();

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public int get(int key) {
        if (!map.containsKey(key)) return -1;
        order.remove(Integer.valueOf(key));
        order.addFirst(key);
        return map.get(key);
    }

    public void put(int key, int value) {
        if (map.containsKey(key)) order.remove(Integer.valueOf(key));
        else if (map.size() == capacity) map.remove(order.removeLast());
        order.addFirst(key);
        map.put(key, value);
    }
}""",
 },
},

# ------------------------------------------------------------------ 10 (BOSS)
{
 "id": "merge-k-sorted-lists",
 "limits": {"lists.length": [0, 10000], "lists[i]": [-10000, 10000]},
 "story": {
   "title": "Every Log at Once",
   "brief": "<p>One relay log tells you what one link saw. You have all of them — "
            "thousands of logs, each sorted by time — and you need the single global "
            "timeline of the entire chain, every event from every link, in order.</p>"
            "<p>Merging them two at a time drags the growing timeline through every merge. "
            "At any moment, the next event in the global timeline is simply the earliest "
            "<em>head</em> among all the logs. Keep those heads where the earliest is "
            "always on top.</p>",
   "directive": "Merge k sorted linked lists into one sorted list.",
   "reward": "In the global timeline the editor is present at every link, at the same "
             "instant, across three continents. Not a person moving through a chain. "
             "Something that is already in all of it."
 },
 "spec": {
   "statement": "<p>You are given an array of <code>k</code> linked lists "
                "<code>lists</code>, each sorted in ascending order.</p>"
                "<p>Merge all of them into one sorted linked list and return its head.</p>",
   "examples": [
     {"input": "lists = [[1,4,5],[1,3,4],[2,6]]", "output": "[1,1,2,3,4,4,5,6]",
      "explain": None},
     {"input": "lists = []", "output": "[]", "explain": None},
     {"input": "lists = [[]]", "output": "[]", "explain": None},
   ],
   "constraints": ["k == lists.length, 0 <= k <= 10^4", "0 <= lists[i].length <= 500",
                   "-10^4 <= lists[i][j] <= 10^4",
                   "the total number of nodes is at most 10^4"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public ListNode mergeKLists(ListNode[] lists) {\n        \n    }\n}",
   "python": "class Solution:\n    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "mergeKLists",
   "args": ["lists"], "arg_types": {"lists": "linked[]"}, "ret": "linked",
   "compare": "exact", "timeout": {"java": 8, "python": 10},
   "time_limit_ms": {"java": 25, "python": 1500},
 },
 "tests": [
   {"in": {"lists": ls}, "out": sorted(x for l in ls for x in l),
    **({"visible": True} if vis else {})}
   for ls, vis in [([[1, 4, 5], [1, 3, 4], [2, 6]], True), ([], True), ([[]], True),
                   ([[], [1], []], False), ([[5, 6, 7]], False),
                   ([[1], [1], [1], [1]], False), ([[-10000], [10000], [0]], False),
                   (MERGEK_WIDE, False), (MERGEK_SINGLES, False)]
 ],
 "hints": [
   "Merging the lists one after another works, but the merged result grows each time and "
   "gets walked again in every merge — O(k * N) overall.",
   "At every step the next node is the smallest of the k current heads. A min-heap gives "
   "you that smallest head in O(log k), and you only ever hold k nodes in it.",
   "Push every non-null head into a min-heap keyed by value; repeatedly pop the smallest, "
   "append it, and push its successor. O(N log k). Divide and conquer — merge pairs, then "
   "pairs of pairs — reaches the same bound with no heap. In Python break ties with an "
   "index, since ListNode objects do not compare.",
 ],
 "complexity": {"time": "O(N log k)", "space": "O(k)"},
 "viz": "linked-list", "viz_input": {"mode": "mergek", "lists": [[1, 4, 5], [1, 3, 4], [2, 6]]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public ListNode mergeKLists(ListNode[] lists) {
        PriorityQueue<ListNode> heap = new PriorityQueue<>((a, b) -> Integer.compare(a.val, b.val));
        for (ListNode l : lists) if (l != null) heap.add(l);
        ListNode dummy = new ListNode(), tail = dummy;
        while (!heap.isEmpty()) {
            ListNode n = heap.poll();
            tail.next = n;
            tail = n;
            if (n.next != null) heap.add(n.next);
        }
        return dummy.next;
    }
}""",
   "python": """import heapq


class Solution:
    def mergeKLists(self, lists):
        heap = [(l.val, i, l) for i, l in enumerate(lists) if l]
        heapq.heapify(heap)
        dummy = tail = ListNode()
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next""",
 },
 "wrong": {
   "note": "Merges only the first two lists and ignores the rest.",
   "java": """class Solution {
    public ListNode mergeKLists(ListNode[] lists) {
        if (lists.length == 0) return null;
        if (lists.length == 1) return lists[0];
        ListNode a = lists[0], b = lists[1], dummy = new ListNode(), tail = dummy;
        while (a != null && b != null) {
            if (a.val <= b.val) { tail.next = a; a = a.next; } else { tail.next = b; b = b.next; }
            tail = tail.next;
        }
        tail.next = a != null ? a : b;
        return dummy.next;
    }
}""",
 },
 "slow": {
   "note": "Correct, but merges the lists one at a time: O(k * N).",
   "java": """class Solution {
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
}""",
 },
},

# ------------------------------------------------------------------ 11 (BOSS)
{
 "id": "reverse-nodes-in-k-group",
 "limits": {"head.length": [1, 5000], "head[i]": [0, 1000], "k": [1, 5000]},
 "story": {
   "title": "The Cipher Blocks",
   "brief": "<p>You have the edited paragraph, and now you know how the edit was hidden: "
            "the original text was cut into blocks of k words and every complete block was "
            "written backwards. The final partial block, too short to reverse, was left "
            "as it was.</p>"
            "<p>Undo it in place. The text is held as a chain of words in memory you are "
            "not allowed to double, so reverse each block by re-pointing, not by "
            "copying.</p>",
   "directive": "Reverse every complete group of k nodes; leave a short tail as is.",
   "reward": "The paragraph reassembles. Eleven words, in the director's own report "
             "format: THE FIRST REPLY WAS SENT FROM INSIDE THE COUNCIL, NOT RED COAST."
 },
 "spec": {
   "statement": "<p>Given the <code>head</code> of a linked list, reverse the nodes of "
                "the list <code>k</code> at a time, and return the modified list.</p>"
                "<p><code>k</code> is a positive integer no greater than the length of the "
                "list. If the number of nodes is not a multiple of <code>k</code>, the "
                "nodes left over at the end stay in their original order.</p>"
                "<p>You may not alter the values in the nodes — only the nodes themselves "
                "may be relinked. Can you use only <strong>O(1)</strong> extra memory?</p>",
   "examples": [
     {"input": "head = [1,2,3,4,5], k = 2", "output": "[2,1,4,3,5]", "explain": None},
     {"input": "head = [1,2,3,4,5], k = 3", "output": "[3,2,1,4,5]",
      "explain": "The last two nodes do not make a full group, so they stay."},
   ],
   "constraints": ["1 <= k <= n <= 5000", "0 <= Node.val <= 1000"],
 },
 "starters": {
   "java": "class Solution {\n    public ListNode reverseKGroup(ListNode head, int k) {\n        \n    }\n}",
   "python": "class Solution:\n    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "reverseKGroup",
   "args": ["head", "k"], "arg_types": {"head": "linked", "k": "int"}, "ret": "linked",
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"head": v, "k": k}, "out": rev_k(v, k), **({"visible": True} if vis else {})}
   for v, k, vis in [([1, 2, 3, 4, 5], 2, True), ([1, 2, 3, 4, 5], 3, True),
                     ([1, 2, 3, 4, 5], 1, False), ([1, 2, 3, 4, 5], 5, False),
                     ([1], 1, False), ([1, 2], 2, False), ([1, 2, 3, 4, 5, 6], 3, False),
                     ([1, 2, 3, 4, 5, 6, 7], 3, False), (REVK_BIG, 7, False),
                     (REVK_BIG, 5000, False)]
 ],
 "hints": [
   "This is 'reverse a linked list', applied to one window at a time — the hard part is "
   "reconnecting each reversed window to what comes before and after it.",
   "Keep a pointer to the node just before the current group. First check that k nodes "
   "actually exist ahead of it; only then reverse them, and stitch the reversed group "
   "between that pointer and the node after the group.",
   "With a dummy before head: find the kth node from groupPrev (stop if it runs out — that "
   "is the untouched tail). Reverse the group using groupNext = kth.next as the initial "
   "'prev', so the group's new tail already points onward. Then groupPrev.next = kth, and "
   "the old first node becomes the new groupPrev. O(n) time, O(1) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(1)"},
 "viz": "linked-list", "viz_input": {"mode": "kgroup", "head": [1, 2, 3, 4, 5, 6, 7, 8], "k": 3},
 "reference": {
   "java": """class Solution {
    public ListNode reverseKGroup(ListNode head, int k) {
        ListNode dummy = new ListNode(0, head), groupPrev = dummy;
        while (true) {
            ListNode kth = groupPrev;
            for (int i = 0; i < k && kth != null; i++) kth = kth.next;
            if (kth == null) break;
            ListNode groupNext = kth.next, prev = groupNext, curr = groupPrev.next;
            while (curr != groupNext) {
                ListNode next = curr.next;
                curr.next = prev;
                prev = curr;
                curr = next;
            }
            ListNode first = groupPrev.next;
            groupPrev.next = kth;
            groupPrev = first;
        }
        return dummy.next;
    }
}""",
   "python": """class Solution:
    def reverseKGroup(self, head, k):
        dummy = ListNode(0, head)
        group_prev = dummy
        while True:
            kth = group_prev
            for _ in range(k):
                kth = kth.next
                if not kth:
                    return dummy.next
            group_next = kth.next
            prev, curr = group_next, group_prev.next
            while curr is not group_next:
                curr.next, prev, curr = prev, curr, curr.next
            first = group_prev.next
            group_prev.next = kth
            group_prev = first""",
 },
 "wrong": {
   "note": "Reverses the short leftover group too: [1,2,3,4,5], k = 3 gives [3,2,1,5,4].",
   "java": """class Solution {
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
}""",
 },
},
]

CINEMATIC = {
 "codename": "THE CHAIN OF COMMAND",
 "title": "End of Chapter Six",
 "text": "The paragraph is eleven words long, and your director reads it twice.\n\n"
         "THE FIRST REPLY WAS SENT FROM INSIDE THE COUNCIL, NOT RED COAST.\n\n"
         "Before the PDC existed, its founding body ran a signals facility. A radio "
         "engineer there answered Trisolaris six weeks before Ye Wenjie did, and was "
         "recorded as dead in a fire the same month. His badge has been used every week "
         "since. The chain that edited your reports loops through one terminal under two "
         "names, and in the global timeline that terminal is present at every link at "
         "once.\n\n"
         "Not a man. Not a group. Something that has been sitting in the Council's network "
         "since before the Council had a name, answering on the carrier band, editing "
         "anything that comes close.\n\n"
         "Your director closes the door and tells you one more thing, quietly. Six days ago "
         "a tracking station recorded an object in high orbit that no agency admits to "
         "launching. Mirror-smooth. Teardrop-shaped. And according to the spectrometer it "
         "was not machined — it was grown, layer by layer, like a crystal or a tree.\n\n"
         "She wants to know who grew it. You are to reconstruct how."
}

if __name__ == "__main__":
    apply(6, MISSIONS, cinematic=CINEMATIC)
