"""Python-side node types, builders and serialisers.

Every serialiser here must produce byte-identical JSON to the matching method in
javaharness/Json.java — validate_content.py asserts that by running each
reference solution down both paths and diffing the pass/fail vectors.
"""
from __future__ import annotations

from collections import deque

MAX_NODES = 100_000


class ListNode:
    __slots__ = ("val", "next")

    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    __slots__ = ("val", "left", "right")

    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class GraphNode:
    __slots__ = ("val", "neighbors")

    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


class RandomNode:
    __slots__ = ("val", "next", "random")

    def __init__(self, val=0, next=None, random=None):
        self.val = val
        self.next = next
        self.random = random


# LeetCode aliases, so pasted solutions compile unchanged.
Node = GraphNode


# ---------------------------------------------------------------- builders

def build_list(vals):
    head = tail = None
    for v in vals:
        n = ListNode(v)
        if head is None:
            head = tail = n
        else:
            tail.next = n
            tail = n
    return head


def build_list_cyclic(vals, pos):
    head = build_list(vals)
    if pos is None or pos < 0 or head is None:
        return head
    tail = head
    while tail.next:
        tail = tail.next
    target = head
    for _ in range(pos):
        target = target.next
    tail.next = target
    return head


def build_tree(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        cur = q.popleft()
        if i < len(vals):
            if vals[i] is not None:
                cur.left = TreeNode(vals[i])
                q.append(cur.left)
            i += 1
        if i < len(vals):
            if vals[i] is not None:
                cur.right = TreeNode(vals[i])
                q.append(cur.right)
            i += 1
    return root


def find_tree_node(root, val):
    stack = [root] if root else []
    while stack:
        n = stack.pop()
        if n.val == val:
            return n
        if n.right:
            stack.append(n.right)
        if n.left:
            stack.append(n.left)
    return None


def build_graph(adj):
    if not adj:
        return None
    nodes = {i: GraphNode(i) for i in range(1, len(adj) + 1)}
    for i in range(1, len(adj) + 1):
        nodes[i].neighbors = [nodes[nb] for nb in adj[i - 1]]
    return nodes[1]


def build_random_list(pairs):
    if not pairs:
        return None
    nodes = [RandomNode(p[0]) for p in pairs]
    for i, p in enumerate(pairs):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        r = p[1]
        nodes[i].random = None if r is None or r < 0 else nodes[r]
    return nodes[0]


# ------------------------------------------------------- alias poisoning
# Clone Graph / Copy List With Random Pointer are really tests of whether you
# built new nodes. Rather than teach the judge about object identity in two
# languages, we mutate the *input* after the call: an aliased "copy" then
# serialises with the poisoned values and fails on plain equality.

def poison_graph(start):
    if start is None:
        return
    seen = {id(start)}
    q = deque([start])
    while q:
        c = q.popleft()
        c.val = -c.val
        for nb in c.neighbors:
            if id(nb) not in seen:
                seen.add(id(nb))
                q.append(nb)


def poison_random_list(head):
    c = head
    while c:
        c.val = -c.val
        c = c.next


def poison_tree(root):
    """Negate every value — see TreeNode.poison on the Java side. Iterative."""
    stack = [root] if root else []
    while stack:
        n = stack.pop()
        n.val = -n.val
        if n.left:
            stack.append(n.left)
        if n.right:
            stack.append(n.right)


POISONERS = {"graph": poison_graph, "random_list": poison_random_list, "tree": poison_tree}


# ------------------------------------------------------------ serialisers

def ser_list(head):
    out = []
    c = head
    while c:
        out.append(c.val)
        if len(out) > MAX_NODES:
            out.append("__CYCLE__")
            break
        c = c.next
    return out


def ser_tree(root):
    out = []
    q = deque([root])
    while q:
        c = q.popleft()
        if c is None:
            out.append(None)
            continue
        out.append(c.val)
        q.append(c.left)
        q.append(c.right)
        if len(out) > MAX_NODES:
            break
    while out and out[-1] is None:
        out.pop()
    return out


def ser_graph(start):
    if start is None:
        return []
    adj = {}
    seen = {id(start)}
    q = deque([start])
    while q:
        c = q.popleft()
        nb = []
        for x in c.neighbors:
            nb.append(x.val)
            if id(x) not in seen:
                seen.add(id(x))
                q.append(x)
        adj[c.val] = sorted(nb)
    return [adj[k] for k in sorted(adj)]


def ser_random(head):
    idx, c, i = {}, head, 0
    while c and i <= MAX_NODES:
        idx[id(c)] = i
        i += 1
        c = c.next
    out, c = [], head
    while c:
        # null (not -1) for a missing random pointer, as LeetCode prints it; a pointer
        # that leaves the returned list (back into the original) also reads null.
        out.append([c.val, None if c.random is None else idx.get(id(c.random))])
        c = c.next
    return out


def serialize(v):
    """Generic result serialiser, mirroring Json.write()."""
    if isinstance(v, ListNode):
        return ser_list(v)
    if isinstance(v, TreeNode):
        return ser_tree(v)
    if isinstance(v, GraphNode):
        return ser_graph(v)
    if isinstance(v, RandomNode):
        return ser_random(v)
    if isinstance(v, (list, tuple)):
        return [serialize(x) for x in v]
    if isinstance(v, set):
        return sorted(serialize(x) for x in v)
    if isinstance(v, dict):
        return {str(k): serialize(x) for k, x in v.items()}
    return v


# --------------------------------------------------------- arg construction
# Type names are the contract between this module and java_runner's literal
# codegen; both tables must cover the same keys.

def build_arg(type_name, value, test=None):
    if type_name == "linked":
        return build_list(value)
    if type_name == "linked_cyclic":
        return build_list_cyclic(value.get("vals", []), value.get("pos", -1))
    if type_name == "linked[]":
        return [build_list(v) for v in value]
    if type_name == "tree":
        return build_tree(value)
    if type_name == "graph":
        return build_graph(value)
    if type_name == "random_list":
        return build_random_list(value)
    if type_name == "char":
        return value if isinstance(value, str) else str(value)
    return value


def resolve_refs(spec, args, built):
    """Turns 'tree_ref' args into real node references (e.g. LCA's p and q)."""
    for name, kind in (spec.get("ref_args") or {}).items():
        if kind == "tree_ref":
            root_name = spec.get("ref_root", "root")
            built[name] = find_tree_node(built[root_name], args[name])
    return built
