#!/usr/bin/env python3
"""Chapter 7 — DROPLET LINEAGE, all 15 missions.

Trees here go up to 10^5 nodes and can be fully skewed, so every expectation
helper is ITERATIVE, and each is cross-checked against an independent
recursive / brute-force formulation on random small trees before it is trusted.
"""
import random
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

sys.setrecursionlimit(10000)   # only the small cross-checks recurse
rng = random.Random(7)


# ------------------------------------------------------------- tree plumbing

class N:
    __slots__ = ("val", "left", "right")

    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def build(level):
    if not level or level[0] is None:
        return None
    root = N(level[0])
    q, i = deque([root]), 1
    while q and i < len(level):
        node = q.popleft()
        if i < len(level) and level[i] is not None:
            node.left = N(level[i])
            q.append(node.left)
        i += 1
        if i < len(level) and level[i] is not None:
            node.right = N(level[i])
            q.append(node.right)
        i += 1
    return root


def ser(root):
    out, q = [], deque([root])
    while q:
        n = q.popleft()
        if n is None:
            out.append(None)
            continue
        out.append(n.val)
        q.append(n.left)
        q.append(n.right)
    while out and out[-1] is None:
        out.pop()
    return out


def postorder(root):
    """Children before parents, iteratively."""
    out, st = [], [root] if root else []
    while st:
        n = st.pop()
        out.append(n)
        if n.left:
            st.append(n.left)
        if n.right:
            st.append(n.right)
    return reversed(out)


def nodes(root):
    return [n for n in postorder(root)]


def random_tree(n, lo, hi, values=None):
    """A random shape: each new node takes a random free child slot."""
    vals = values if values is not None else [rng.randint(lo, hi) for _ in range(n)]
    if not vals:
        return None
    root = N(vals[0])
    slots = [(root, "left"), (root, "right")]
    for v in vals[1:]:
        k = rng.randrange(len(slots))
        parent, side = slots[k]
        slots[k] = slots[-1]
        slots.pop()
        child = N(v)
        setattr(parent, side, child)
        slots.append((child, "left"))
        slots.append((child, "right"))
    return root


def bst_insert_all(values):
    root = None
    for v in values:
        if root is None:
            root = N(v)
            continue
        cur = root
        while True:
            if v < cur.val:
                if cur.left is None:
                    cur.left = N(v)
                    break
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = N(v)
                    break
                cur = cur.right
    return root


def chain(vals, side="right"):
    if not vals:
        return None
    root = cur = N(vals[0])
    for v in vals[1:]:
        child = N(v)
        setattr(cur, side, child)
        cur = child
    return root


def perfect(depth, start=1):
    vals = list(range(start, start + 2 ** depth - 1))
    return build(vals)


# ----------------------------------------------------------- expectations

def inverted(root):
    copy = build(ser(root))
    for n in postorder(copy):
        n.left, n.right = n.right, n.left
    return ser(copy)


def heights(root):
    h = {}
    for n in postorder(root):
        h[id(n)] = 1 + max(h.get(id(n.left), 0), h.get(id(n.right), 0))
    return h


def max_depth(root):
    return heights(root).get(id(root), 0) if root else 0


def diameter(root):
    h, best = heights(root), 0
    for n in postorder(root):
        best = max(best, h.get(id(n.left), 0) + h.get(id(n.right), 0))
    return best


def balanced(root):
    h = heights(root)
    return all(abs(h.get(id(n.left), 0) - h.get(id(n.right), 0)) <= 1 for n in postorder(root))


def same(a, b):
    return ser(a) == ser(b)


def subtree(root, sub):
    target = ser(sub)
    return any(ser(n) == target for n in postorder(root))


def lca_bst(root, p, q):
    cur = root
    while cur:
        if p < cur.val and q < cur.val:
            cur = cur.left
        elif p > cur.val and q > cur.val:
            cur = cur.right
        else:
            return cur.val


def level_order(root):
    out, q = [], deque([root] if root else [])
    while q:
        out.append([])
        for _ in range(len(q)):
            n = q.popleft()
            out[-1].append(n.val)
            if n.left:
                q.append(n.left)
            if n.right:
                q.append(n.right)
    return out


def right_view(root):
    return [lvl[-1] for lvl in level_order(root)]


def good_nodes(root):
    count, st = 0, [(root, float("-inf"))] if root else []
    while st:
        n, best = st.pop()
        if n.val >= best:
            count += 1
        m = max(best, n.val)
        if n.left:
            st.append((n.left, m))
        if n.right:
            st.append((n.right, m))
    return count


def valid_bst(root):
    st = [(root, float("-inf"), float("inf"))] if root else []
    while st:
        n, lo, hi = st.pop()
        if not lo < n.val < hi:
            return False
        if n.left:
            st.append((n.left, lo, n.val))
        if n.right:
            st.append((n.right, n.val, hi))
    return True


def inorder(root):
    out, st, cur = [], [], root
    while st or cur:
        while cur:
            st.append(cur)
            cur = cur.left
        cur = st.pop()
        out.append(cur.val)
        cur = cur.right
    return out


def preorder(root):
    out, st = [], [root] if root else []
    while st:
        n = st.pop()
        out.append(n.val)
        if n.right:
            st.append(n.right)
        if n.left:
            st.append(n.left)
    return out


def max_path(root):
    gain, best = {}, float("-inf")
    for n in postorder(root):
        l = max(gain.get(id(n.left), 0), 0)
        r = max(gain.get(id(n.right), 0), 0)
        best = max(best, n.val + l + r)
        gain[id(n)] = n.val + max(l, r)
    return best


# ---- independent formulations, for the cross-check only ------------------------

def r_depth(n):
    return 0 if n is None else 1 + max(r_depth(n.left), r_depth(n.right))


def r_diameter(root):
    """Brute force: longest path between ANY two nodes, by BFS from every node."""
    if root is None:
        return 0
    adj = {}
    for n in nodes(root):
        adj.setdefault(id(n), [])
        for c in (n.left, n.right):
            if c:
                adj[id(n)].append(id(c))
                adj.setdefault(id(c), []).append(id(n))
    best = 0
    for start in adj:
        dist, q = {start: 0}, deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        best = max(best, max(dist.values()))
    return best


def r_balanced(n):
    if n is None:
        return True
    return abs(r_depth(n.left) - r_depth(n.right)) <= 1 and r_balanced(n.left) and r_balanced(n.right)


def r_max_path(root):
    """Brute force: every pair of nodes, summing the unique path between them."""
    ns = nodes(root)
    parent = {}
    for n in ns:
        for c in (n.left, n.right):
            if c:
                parent[id(c)] = n

    def path_to_root(n):
        out = [n]
        while id(out[-1]) in parent:
            out.append(parent[id(out[-1])])
        return out

    best = max(n.val for n in ns)
    for a in ns:
        pa = path_to_root(a)
        ida = {id(x): i for i, x in enumerate(pa)}
        for b in ns:
            pb = path_to_root(b)
            j = next(j for j, x in enumerate(pb) if id(x) in ida)
            i = ida[id(pb[j])]
            best = max(best, sum(x.val for x in pa[:i + 1]) + sum(x.val for x in pb[:j]))
    return best


def r_good(n, best=float("-inf")):
    if n is None:
        return 0
    return (n.val >= best) + r_good(n.left, max(best, n.val)) + r_good(n.right, max(best, n.val))


def r_valid(n, lo=float("-inf"), hi=float("inf")):
    return n is None or (lo < n.val < hi and r_valid(n.left, lo, n.val) and r_valid(n.right, n.val, hi))


for _ in range(250):
    t = random_tree(rng.randint(1, 9), -9, 9)
    assert max_depth(t) == r_depth(t)
    assert diameter(t) == r_diameter(t), ser(t)
    assert balanced(t) == r_balanced(t), ser(t)
    assert max_path(t) == r_max_path(t), ser(t)
    assert good_nodes(t) == r_good(t)
    assert ser(build(ser(t))) == ser(t)
    b = bst_insert_all(rng.sample(range(-20, 20), rng.randint(1, 9)))
    assert valid_bst(b) and r_valid(b)
    assert inorder(b) == sorted(inorder(b))
    assert valid_bst(t) == r_valid(t)

# ------------------------------------------------------------- stress inputs

DEPTH_SKEW = ser(chain([rng.randint(-100, 100) for _ in range(10000)]))
DEPTH_RAND = ser(random_tree(10000, -100, 100))
DIAM_SKEW = ser(chain([rng.randint(-100, 100) for _ in range(10000)], side="left"))
DIAM_RAND = ser(random_tree(10000, -100, 100))
BAL_PERFECT = ser(perfect(12))
BAL_RAND = ser(random_tree(5000, -10000, 10000))
_sub_src = random_tree(2000, -10000, 10000)
_sub_pick = [n for n in nodes(_sub_src) if 50 <= len(nodes(n)) <= 1000][0]
SUB_ROOT = ser(_sub_src)
SUB_YES = ser(_sub_pick)
SUB_NO = list(SUB_YES)
SUB_NO[-1] = 10001 - 1 if SUB_NO[-1] != 10000 else -10000   # a value no node can supply
LCA_VALUES = rng.sample(range(-10 ** 9, 10 ** 9), 100000)
LCA_TREE = bst_insert_all(LCA_VALUES)
LCA_BIG = ser(LCA_TREE)
LCA_P, LCA_Q = rng.sample(LCA_VALUES, 2)
LEVEL_RAND = ser(random_tree(2000, -1000, 1000))
GOOD_DEEP = ser(chain([rng.randint(-10000, 10000) for _ in range(100000)]))
GOOD_RAND = ser(random_tree(100000, -10000, 10000))
VALID_BIG = ser(bst_insert_all(rng.sample(range(-10 ** 6, 10 ** 6), 10000)))
_bad = build(VALID_BIG)
_bad_nodes = nodes(_bad)
_bad_nodes[1].val, _bad_nodes[-2].val = _bad_nodes[-2].val, _bad_nodes[1].val
VALID_BAD = ser(_bad)
VALID_SKEW = ser(chain(list(range(10000))))
KTH_TREE = bst_insert_all(rng.sample(range(0, 10001), 10000))
KTH_BIG, KTH_K = ser(KTH_TREE), 7777
_bt = random_tree(3000, 0, 0, values=rng.sample(range(-3000, 3001), 3000))
BUILD_PRE, BUILD_IN, BUILD_OUT = preorder(_bt), inorder(_bt), ser(_bt)
_bt_skew = chain(rng.sample(range(-3000, 3001), 3000), side="left")
BUILD_SKEW = (preorder(_bt_skew), inorder(_bt_skew), ser(_bt_skew))
PATH_RAND = ser(random_tree(30000, -1000, 1000))
PATH_DEEP = ser(chain([rng.randint(-1000, 1000) for _ in range(30000)]))
CODEC_SKEW = ser(chain([rng.randint(-1000, 1000) for _ in range(10000)], side="left"))
CODEC_RAND = ser(random_tree(10000, -1000, 1000))

TREE_JAVA_DOC = ("/**\n * Definition for a binary tree node.\n * public class TreeNode {\n"
                 " *     int val;\n *     TreeNode left;\n *     TreeNode right;\n"
                 " *     TreeNode() {}\n *     TreeNode(int val) { this.val = val; }\n"
                 " *     TreeNode(int val, TreeNode left, TreeNode right) {\n"
                 " *         this.val = val;\n *         this.left = left;\n *         this.right = right;\n"
                 " *     }\n * }\n */\n")
TREE_PY_DOC = ("# class TreeNode:\n#     def __init__(self, val=0, left=None, right=None):\n"
               "#         self.val = val\n#         self.left = left\n#         self.right = right\n\n")


def jstart(sig):
    return TREE_JAVA_DOC + "class Solution {\n    " + sig + " {\n        \n    }\n}"


def pstart(sig):
    return TREE_PY_DOC + "class Solution:\n    " + sig + ":\n        pass"


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "invert-binary-tree",
 "limits": {"root.nodes": [0, 100], "root[i]": [-100, 100]},
 "story": {
   "title": "The Mirror Image",
   "brief": "<p>The object in orbit was imaged once, by a telescope that flips its "
            "frames left to right. Every structure analysis since has been done on the "
            "mirror image.</p>"
            "<p>The growth record you recovered is a branching structure: every layer "
            "spawns at most two layers beneath it. Before anything else, put it back the "
            "right way round — swap every left and right, all the way down.</p>",
   "directive": "Invert the binary tree (mirror it) and return its root.",
   "reward": "Corrected, the structure is no longer symmetric. It is asymmetric in "
             "exactly one way: every branch grows a little more on one side, like a "
             "plant leaning toward a light that is not there."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary tree, invert the tree — swap "
                "the left and right child of every node — and return its root.</p>",
   "examples": [
     {"input": "root = [4,2,7,1,3,6,9]", "output": "[4,7,2,9,6,3,1]", "explain": None},
     {"input": "root = [2,1,3]", "output": "[2,3,1]", "explain": None},
     {"input": "root = []", "output": "[]", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 100", "-100 <= Node.val <= 100"],
 },
 "starters": {"java": jstart("public TreeNode invertTree(TreeNode root)"),
              "python": pstart("def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]")},
 "judge": {"kind": "function", "entry": "invertTree", "args": ["root"],
           "arg_types": {"root": "tree"}, "ret": "tree", "compare": "exact",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"root": v}, inverted(build(v)), vis) for v, vis in [
     ([4, 2, 7, 1, 3, 6, 9], True), ([2, 1, 3], True), ([], True), ([1], False),
     ([1, 2], False), ([1, None, 2, None, 3], False), ([5, 4, None, 3, None, 2], False),
     (ser(random_tree(100, -100, 100)), False)]],
 "hints": [
   "Inverting a tree is the same operation at every node: swap its two children. "
   "What does that suggest about the shape of the solution?",
   "Recursively invert the left subtree and the right subtree, then swap them — or swap "
   "first and recurse into both. A null node is already inverted.",
   "One line in most languages: root.left, root.right = invert(root.right), "
   "invert(root.left). A BFS with a queue, swapping children of each dequeued node, "
   "avoids recursion. Swapping only the root's children is the bug that passes [2,1,3]. "
   "O(n) time, O(h) space.",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "invert", "root": [4, 2, 7, 1, 3, 6, 9]},
 "reference": {
   "java": """class Solution {
    public TreeNode invertTree(TreeNode root) {
        if (root == null) return null;
        TreeNode left = invertTree(root.left);
        root.left = invertTree(root.right);
        root.right = left;
        return root;
    }
}""",
   "python": """class Solution:
    def invertTree(self, root):
        if root is None:
            return None
        root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
        return root""",
 },
 "wrong": {
   "note": "Swaps only the root's children, so deeper levels stay un-mirrored.",
   "java": """class Solution {
    public TreeNode invertTree(TreeNode root) {
        if (root == null) return null;
        TreeNode tmp = root.left;
        root.left = root.right;
        root.right = tmp;
        return root;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "maximum-depth-of-binary-tree",
 "limits": {"root.nodes": [0, 10000], "root[i]": [-100, 100]},
 "story": {
   "title": "How Many Generations",
   "brief": "<p>The growth record is a lineage: each layer grew from the one above it. "
            "The first question the spectroscopists ask is the simplest — how many "
            "generations deep does it go? Count the layers on the longest line from the "
            "seed to a tip.</p>",
   "directive": "Return the number of nodes on the longest root-to-leaf path.",
   "reward": "Ten thousand generations. Grown one layer at a time, that is not a "
             "manufacturing run. That is a lifetime — something tended this object for "
             "longer than our species has had writing."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary tree, return its maximum "
                "depth: the number of nodes along the longest path from the root down to "
                "the farthest leaf.</p>",
   "examples": [
     {"input": "root = [3,9,20,null,null,15,7]", "output": "3", "explain": None},
     {"input": "root = [1,null,2]", "output": "2", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 10^4", "-100 <= Node.val <= 100"],
 },
 "starters": {"java": jstart("public int maxDepth(TreeNode root)"),
              "python": pstart("def maxDepth(self, root: Optional[TreeNode]) -> int")},
 "judge": {"kind": "function", "entry": "maxDepth", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 8}},
 "tests": [t({"root": v}, max_depth(build(v)), vis) for v, vis in [
     ([3, 9, 20, None, None, 15, 7], True), ([1, None, 2], True), ([], False), ([0], False),
     ([1, 2, 3, 4, None, None, 5, 6], False), (DEPTH_SKEW, False), (DEPTH_RAND, False)]],
 "hints": [
   "The depth of a tree is one more than the depth of its deeper subtree.",
   "Recursion: depth(null) = 0, depth(node) = 1 + max(depth(left), depth(right)).",
   "Count NODES, not edges — a single node has depth 1. For a version that cannot "
   "overflow the stack on a 10^4-deep tree, BFS level by level and count the levels. "
   "O(n) time.",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "depth", "root": [3, 9, 20, None, None, 15, 7]},
 "reference": {
   "java": """class Solution {
    public int maxDepth(TreeNode root) {
        if (root == null) return 0;
        return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
    }
}""",
   "python": """class Solution:
    def maxDepth(self, root):
        if root is None:
            return 0
        return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))""",
 },
 "wrong": {
   "note": "Counts edges instead of nodes, so every answer is one short.",
   "java": """class Solution {
    public int maxDepth(TreeNode root) {
        if (root == null || (root.left == null && root.right == null)) return 0;
        return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "diameter-of-binary-tree",
 "limits": {"root.nodes": [1, 10000], "root[i]": [-100, 100]},
 "story": {
   "title": "The Longest Filament",
   "brief": "<p>Stress analysis needs the longest filament in the structure: the longest "
            "path between <em>any</em> two tips, counted in links. It may run up through "
            "the seed — or it may never touch the seed at all, folding through some branch "
            "deep inside.</p>"
            "<p>Measure every subtree's height once. Measuring it again at every ancestor "
            "is how the last analyst's job ran over the weekend.</p>",
   "directive": "Return the number of edges on the longest path between any two nodes.",
   "reward": "The longest filament does not pass through the seed. It runs between two "
             "branches on the same side — a structural spine added late, as if the thing "
             "was reinforced after it was launched."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary tree, return the length of "
                "its <strong>diameter</strong>: the number of edges on the longest path "
                "between any two nodes. The path may or may not pass through the root.</p>",
   "examples": [
     {"input": "root = [1,2,3,4,5]", "output": "3",
      "explain": "The path 4 → 2 → 1 → 3 (or 5 → 2 → 1 → 3) has 3 edges."},
     {"input": "root = [1,2]", "output": "1", "explain": None},
   ],
   "constraints": ["1 <= number of nodes <= 10^4", "-100 <= Node.val <= 100"],
 },
 "starters": {"java": jstart("public int diameterOfBinaryTree(TreeNode root)"),
              "python": pstart("def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int")},
 "judge": {"kind": "function", "entry": "diameterOfBinaryTree", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 10},
           "time_limit_ms": {"java": 20, "python": 1500}},
 "tests": [t({"root": v}, diameter(build(v)), vis) for v, vis in [
     ([1, 2, 3, 4, 5], True), ([1, 2], True), ([1], False),
     # the longest path never touches the root
     ([1, 2, None, 3, 4, 5, None, None, 6, 7, None, None, 8], False),
     ([4, -7, -3, None, None, -9, -3, 9, -7, -4, None, 6, None, -6, -6, None, None, 0, 6,
       5, None, 9, None, None, -1, -4, None, None, None, -2], False),
     (DIAM_SKEW, False), (DIAM_RAND, False)]],
 "hints": [
   "The longest path through a particular node is height(left) + height(right) — it goes "
   "down the deepest branch on each side. The answer is the best of that over all nodes.",
   "You are already computing heights recursively; compute the 'through this node' value "
   "at the same time and keep a running maximum, instead of a separate pass per node.",
   "One post-order DFS: height(n) returns 1 + max(hl, hr) and updates best = max(best, hl + "
   "hr) on the way. Calling a separate height() at every node re-walks each subtree from "
   "every ancestor — O(n^2) on a skewed tree, which the 10^4-deep case is there to catch. "
   "Answer in edges, so a single node has diameter 0.",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "diameter", "root": [1, 2, 3, 4, 5, None, None, 8, None, None, 9]},
 "reference": {
   "java": """class Solution {
    private int best = 0;

    public int diameterOfBinaryTree(TreeNode root) {
        height(root);
        return best;
    }

    private int height(TreeNode n) {
        if (n == null) return 0;
        int l = height(n.left), r = height(n.right);
        best = Math.max(best, l + r);
        return 1 + Math.max(l, r);
    }
}""",
   "python": """class Solution:
    def diameterOfBinaryTree(self, root):
        best = 0

        def height(n):
            nonlocal best
            if n is None:
                return 0
            l, r = height(n.left), height(n.right)
            best = max(best, l + r)
            return 1 + max(l, r)

        height(root)
        return best""",
 },
 "wrong": {
   "note": "Only measures the path through the root, missing diameters that fold "
           "inside one branch.",
   "java": """class Solution {
    public int diameterOfBinaryTree(TreeNode root) {
        return height(root.left) + height(root.right);
    }

    private int height(TreeNode n) {
        return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
    }
}""",
 },
 "slow": {
   "note": "Correct, but recomputes subtree heights from every ancestor: O(n^2) on a "
           "skewed tree.",
   "java": """class Solution {
    public int diameterOfBinaryTree(TreeNode root) {
        if (root == null) return 0;
        int through = height(root.left) + height(root.right);
        return Math.max(through,
                Math.max(diameterOfBinaryTree(root.left), diameterOfBinaryTree(root.right)));
    }

    private int height(TreeNode n) {
        return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "balanced-binary-tree",
 "limits": {"root.nodes": [0, 5000], "root[i]": [-10000, 10000]},
 "story": {
   "title": "Load Bearing",
   "brief": "<p>A grown structure survives launch only if it is balanced at <em>every</em> "
            "branch point: the two sides of each node may differ in height by at most "
            "one layer. Balance at the seed alone proves nothing — a perfectly balanced "
            "trunk can carry a lopsided branch that snaps first.</p>",
   "directive": "Return true if every node's subtrees differ in height by at most 1.",
   "reward": "Balanced everywhere — to within a single layer, across ten thousand "
             "generations. Nothing grows that evenly by accident. It was pruned."
 },
 "spec": {
   "statement": "<p>Given a binary tree, determine whether it is "
                "<strong>height-balanced</strong>: for <em>every</em> node, the heights "
                "of its left and right subtrees differ by no more than one.</p>",
   "examples": [
     {"input": "root = [3,9,20,null,null,15,7]", "output": "true", "explain": None},
     {"input": "root = [1,2,2,3,3,null,null,4,4]", "output": "false", "explain": None},
     {"input": "root = []", "output": "true", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 5000", "-10^4 <= Node.val <= 10^4"],
 },
 "starters": {"java": jstart("public boolean isBalanced(TreeNode root)"),
              "python": pstart("def isBalanced(self, root: Optional[TreeNode]) -> bool")},
 "judge": {"kind": "function", "entry": "isBalanced", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 8}},
 "tests": [t({"root": v}, balanced(build(v)), vis) for v, vis in [
     ([3, 9, 20, None, None, 15, 7], True), ([1, 2, 2, 3, 3, None, None, 4, 4], True),
     ([], True), ([1], False), ([1, None, 2, None, 3], False),
     # balanced at the root, unbalanced one level down
     ([1, 2, 2, 3, None, None, 3, 4, None, None, 4], False),
     (BAL_PERFECT, False), (BAL_RAND, False)]],
 "hints": [
   "Checking |height(left) - height(right)| <= 1 at the root is not enough — the "
   "condition has to hold at every node, and [1,2,2,3,null,null,3,4,null,null,4] is "
   "balanced at the root only.",
   "Compute heights bottom-up, and let the height function also report imbalance, so "
   "each subtree is measured exactly once.",
   "Return -1 from height() as soon as either child is -1 or their heights differ by more "
   "than one; otherwise return 1 + max. The tree is balanced iff the root's result is not "
   "-1. O(n). Calling height() fresh at every node is O(n log n)–O(n^2).",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "balanced", "root": [1, 2, 2, 3, 3, None, None, 4, 4]},
 "reference": {
   "java": """class Solution {
    public boolean isBalanced(TreeNode root) {
        return height(root) != -1;
    }

    private int height(TreeNode n) {
        if (n == null) return 0;
        int l = height(n.left);
        if (l == -1) return -1;
        int r = height(n.right);
        if (r == -1 || Math.abs(l - r) > 1) return -1;
        return 1 + Math.max(l, r);
    }
}""",
   "python": """class Solution:
    def isBalanced(self, root):
        def height(n):
            if n is None:
                return 0
            l = height(n.left)
            if l < 0:
                return -1
            r = height(n.right)
            if r < 0 or abs(l - r) > 1:
                return -1
            return 1 + max(l, r)

        return height(root) >= 0""",
 },
 "wrong": {
   "note": "Checks balance at the root only.",
   "java": """class Solution {
    public boolean isBalanced(TreeNode root) {
        if (root == null) return true;
        return Math.abs(height(root.left) - height(root.right)) <= 1;
    }

    private int height(TreeNode n) {
        return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "same-tree",
 "limits": {"p.nodes": [0, 100], "q.nodes": [0, 100], "p[i]": [-10000, 10000],
            "q[i]": [-10000, 10000]},
 "story": {
   "title": "Twins",
   "brief": "<p>A second tracking station has its own growth record of the object. If the "
            "two records are the same tree — same shape, same values at every position — "
            "the object was imaged twice. If not, there are two objects.</p>"
            "<p>Same values in the same order are not enough. Shape matters.</p>",
   "directive": "Return true if the two trees are structurally identical with equal values.",
   "reward": "Identical in every node. One object, imaged twice — which means the second "
             "station's record, dated three days earlier, saw it before it was launched."
 },
 "spec": {
   "statement": "<p>Given the roots of two binary trees <code>p</code> and "
                "<code>q</code>, check whether they are the same: structurally identical, "
                "with equal values in corresponding nodes.</p>",
   "examples": [
     {"input": "p = [1,2,3], q = [1,2,3]", "output": "true", "explain": None},
     {"input": "p = [1,2], q = [1,null,2]", "output": "false", "explain": None},
     {"input": "p = [1,2,1], q = [1,1,2]", "output": "false", "explain": None},
   ],
   "constraints": ["0 <= number of nodes in each tree <= 100", "-10^4 <= Node.val <= 10^4"],
 },
 "starters": {"java": jstart("public boolean isSameTree(TreeNode p, TreeNode q)"),
              "python": pstart("def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool")},
 "judge": {"kind": "function", "entry": "isSameTree", "args": ["p", "q"],
           "arg_types": {"p": "tree", "q": "tree"}, "compare": "exact",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"p": a, "q": b}, same(build(a), build(b)), vis) for a, b, vis in [
     ([1, 2, 3], [1, 2, 3], True), ([1, 2], [1, None, 2], True), ([1, 2, 1], [1, 1, 2], True),
     ([], [], False), ([1], [], False),
     # same in-order sequence, different shape
     ([2, 1], [1, None, 2], False),
     ([10, 5, 15], [10, 5, None, None, 15], False)] + [
     (lambda v: (v, list(v)))(ser(random_tree(100, -10000, 10000))) + (False,)]],
 "hints": [
   "Two trees are the same exactly when their roots match and both pairs of subtrees "
   "are the same.",
   "Handle the base cases first: both null → same; exactly one null → different; values "
   "differ → different. Then recurse left-with-left and right-with-right.",
   "Comparing traversals is a trap: [2,1] and [1,null,2] have the same in-order sequence "
   "but different shapes. A single recursive comparison is O(n) and needs no extra "
   "storage beyond the recursion.",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "same", "p": [1, 2, 3, 4], "q": [1, 2, 3, None, 4]},
 "reference": {
   "java": """class Solution {
    public boolean isSameTree(TreeNode p, TreeNode q) {
        if (p == null || q == null) return p == q;
        return p.val == q.val && isSameTree(p.left, q.left) && isSameTree(p.right, q.right);
    }
}""",
   "python": """class Solution:
    def isSameTree(self, p, q):
        if p is None or q is None:
            return p is q
        return p.val == q.val and self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)""",
 },
 "wrong": {
   "note": "Compares in-order traversals, which ignore shape: [2,1] equals [1,null,2].",
   "java": """import java.util.*;

class Solution {
    public boolean isSameTree(TreeNode p, TreeNode q) {
        List<Integer> a = new ArrayList<>(), b = new ArrayList<>();
        walk(p, a);
        walk(q, b);
        return a.equals(b);
    }

    private void walk(TreeNode n, List<Integer> out) {
        if (n == null) return;
        walk(n.left, out);
        out.add(n.val);
        walk(n.right, out);
    }
}""",
 },
},

# ------------------------------------------------------------------ 6
{
 "id": "subtree-of-another-tree",
 "limits": {"root.nodes": [1, 2000], "subRoot.nodes": [1, 1000], "root[i]": [-10000, 10000],
            "subRoot[i]": [-10000, 10000]},
 "story": {
   "title": "The Graft",
   "brief": "<p>Metallurgy found a pattern inside the object — a small branching motif — "
            "and wants to know whether it appears anywhere in the full growth record as a "
            "complete branch: that node and <em>everything beneath it</em>, exactly.</p>"
            "<p>The motif's seed value appears more than once in the record. The first "
            "match is not necessarily the one.</p>",
   "directive": "Return true if subRoot occurs in root as a complete subtree.",
   "reward": "Found — but deep inside, not at the surface. The motif was grafted in, a "
             "branch from something else entirely. The object was grown from two "
             "lineages."
 },
 "spec": {
   "statement": "<p>Given the roots of two binary trees <code>root</code> and "
                "<code>subRoot</code>, return <code>true</code> if some subtree of "
                "<code>root</code> has the same structure and node values as "
                "<code>subRoot</code>.</p>"
                "<p>A subtree of <code>root</code> is a node of <code>root</code> together "
                "with <strong>all</strong> of its descendants. The tree itself counts as one "
                "of its subtrees.</p>",
   "examples": [
     {"input": "root = [3,4,5,1,2], subRoot = [4,1,2]", "output": "true", "explain": None},
     {"input": "root = [3,4,5,1,2,null,null,null,null,0], subRoot = [4,1,2]",
      "output": "false", "explain": "The 4 in root has an extra descendant, 0."},
   ],
   "constraints": ["1 <= nodes in root <= 2000", "1 <= nodes in subRoot <= 1000",
                   "-10^4 <= Node.val <= 10^4"],
 },
 "starters": {"java": jstart("public boolean isSubtree(TreeNode root, TreeNode subRoot)"),
              "python": pstart("def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool")},
 "judge": {"kind": "function", "entry": "isSubtree", "args": ["root", "subRoot"],
           "arg_types": {"root": "tree", "subRoot": "tree"}, "compare": "exact",
           "timeout": {"java": 8, "python": 10}},
 "tests": [t({"root": a, "subRoot": b}, subtree(build(a), build(b)), vis) for a, b, vis in [
     ([3, 4, 5, 1, 2], [4, 1, 2], True),
     ([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2], True),
     ([1, 1], [1], False), ([1], [1], False), ([1, 2, 3], [2, 3], False),
     # the seed value matches twice; only the SECOND occurrence is the subtree
     ([5, 4, 4, None, None, 1, 2], [4, 1, 2], False),
     (SUB_ROOT, SUB_YES, False), (SUB_ROOT, SUB_NO, False)]],
 "hints": [
   "You already know how to test whether two trees are identical. The question is just "
   "which node of root to start that test from.",
   "Try every node of root as a candidate: isSubtree(root, sub) = same(root, sub) || "
   "isSubtree(root.left, sub) || isSubtree(root.right, sub).",
   "Do not stop at the first node whose value matches subRoot's root — the same value can "
   "appear several times and only one occurrence may carry the right descendants. The "
   "candidate-by-candidate check is O(m * n), fine here; serialising both trees with null "
   "markers and doing a substring search gets O(m + n).",
 ],
 "complexity": {"time": "O(m * n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "subtree", "root": [3, 4, 5, 1, 2], "subRoot": [4, 1, 2]},
 "reference": {
   "java": """class Solution {
    public boolean isSubtree(TreeNode root, TreeNode subRoot) {
        if (root == null) return false;
        return same(root, subRoot) || isSubtree(root.left, subRoot) || isSubtree(root.right, subRoot);
    }

    private boolean same(TreeNode a, TreeNode b) {
        if (a == null || b == null) return a == b;
        return a.val == b.val && same(a.left, b.left) && same(a.right, b.right);
    }
}""",
   "python": """class Solution:
    def isSubtree(self, root, subRoot):
        def same(a, b):
            if a is None or b is None:
                return a is b
            return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

        if root is None:
            return False
        return same(root, subRoot) or self.isSubtree(root.left, subRoot) or self.isSubtree(root.right, subRoot)""",
 },
 "wrong": {
   "note": "Tests only the first node whose value matches subRoot's root.",
   "java": """class Solution {
    public boolean isSubtree(TreeNode root, TreeNode subRoot) {
        return same(find(root, subRoot.val), subRoot);
    }

    private TreeNode find(TreeNode n, int v) {
        if (n == null) return null;
        if (n.val == v) return n;
        TreeNode l = find(n.left, v);
        return l != null ? l : find(n.right, v);
    }

    private boolean same(TreeNode a, TreeNode b) {
        if (a == null || b == null) return a == b;
        return a.val == b.val && same(a.left, b.left) && same(a.right, b.right);
    }
}""",
 },
},

# ------------------------------------------------------------------ 7
{
 "id": "lowest-common-ancestor-of-a-binary-search-tree",
 "limits": {"root.nodes": [2, 100000], "root[i]": [-10 ** 9, 10 ** 9]},
 "story": {
   "title": "The Common Origin",
   "brief": "<p>The growth record is ordered: every layer grown off a node to its left "
            "is smaller in mass, every layer to its right is larger. Two flaw sites have "
            "been found. Metallurgy wants the deepest layer that contains both — the point "
            "where whatever went wrong first began.</p>"
            "<p>You are standing at the seed. The ordering tells you which way to go "
            "without looking anywhere else.</p>",
   "directive": "Return the lowest common ancestor of nodes p and q in a BST.",
   "reward": "Both flaws descend from one layer, grown in the same week as the graft. "
             "The flaws are not flaws. They are where the second lineage was joined on."
 },
 "spec": {
   "statement": "<p>Given a binary search tree (BST), find the <strong>lowest common "
                "ancestor</strong> (LCA) of two given nodes <code>p</code> and "
                "<code>q</code>: the lowest node that has both as descendants (a node is "
                "allowed to be a descendant of itself).</p>"
                "<p>All values are unique, and <code>p</code> and <code>q</code> exist in "
                "the tree. The result is shown by its value.</p>",
   "examples": [
     {"input": "root = [6,2,8,0,4,7,9,null,null,3,5], p = 2, q = 8", "output": "6",
      "explain": None},
     {"input": "root = [6,2,8,0,4,7,9,null,null,3,5], p = 2, q = 4", "output": "2",
      "explain": "A node can be its own ancestor."},
     {"input": "root = [2,1], p = 2, q = 1", "output": "2", "explain": None},
   ],
   "constraints": ["2 <= number of nodes <= 10^5", "-10^9 <= Node.val <= 10^9",
                   "all values are unique", "p != q, and both exist in the BST"],
 },
 "starters": {
   "java": TREE_JAVA_DOC + "class Solution {\n    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {\n        \n    }\n}",
   "python": TREE_PY_DOC + "class Solution:\n    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':\n        pass",
 },
 "judge": {"kind": "function", "entry": "lowestCommonAncestor", "args": ["root", "p", "q"],
           "arg_types": {"root": "tree"}, "ref_args": {"p": "tree_ref", "q": "tree_ref"},
           "ref_root": "root", "ret": "tree_val", "compare": "exact",
           "timeout": {"java": 8, "python": 10}},
 "tests": [t({"root": r, "p": p, "q": q}, lca_bst(build(r), p, q), vis) for r, p, q, vis in [
     ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8, True),
     ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4, True),
     ([2, 1], 2, 1, True),
     ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 3, 5, False),
     ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 0, 5, False),
     ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 7, 9, False),
     (LCA_BIG, LCA_P, LCA_Q, False),
     (LCA_BIG, LCA_VALUES[0], LCA_VALUES[1], False)]],
 "hints": [
   "In a BST every value to the left of a node is smaller and every value to the right "
   "is larger. If p and q are both smaller than the current node, where must their common "
   "ancestor be?",
   "Walk down from the root: both smaller → go left; both larger → go right. The first "
   "node where they split (or that equals one of them) is the answer.",
   "That is O(h) time and O(1) space with a simple loop — no need to search for p and q "
   "first. Returning p whenever both are on the same side is the bug: the split can happen "
   "well below the root without involving p itself.",
 ],
 "complexity": {"time": "O(h)", "space": "O(1)"},
 "viz": "tree-traversal", "viz_input": {"mode": "lca", "root": [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], "p": 3, "q": 5},
 "reference": {
   "java": """class Solution {
    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
        TreeNode cur = root;
        while (cur != null) {
            if (p.val < cur.val && q.val < cur.val) cur = cur.left;
            else if (p.val > cur.val && q.val > cur.val) cur = cur.right;
            else return cur;
        }
        return null;
    }
}""",
   "python": """class Solution:
    def lowestCommonAncestor(self, root, p, q):
        cur = root
        while cur:
            if p.val < cur.val and q.val < cur.val:
                cur = cur.left
            elif p.val > cur.val and q.val > cur.val:
                cur = cur.right
            else:
                return cur""",
 },
 "wrong": {
   "note": "Returns p whenever p and q fall on the same side of the root, instead of "
           "walking down to where they split.",
   "java": """class Solution {
    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
        boolean pLeft = p.val < root.val, qLeft = q.val < root.val;
        if (p == root || q == root || pLeft != qLeft) return root;
        return p;
    }
}""",
 },
},

# ------------------------------------------------------------------ 8
{
 "id": "binary-tree-level-order-traversal",
 "limits": {"root.nodes": [0, 2000], "root[i]": [-1000, 1000]},
 "story": {
   "title": "Generation by Generation",
   "brief": "<p>The spectrometer reads the object in shells, from the outside in — which "
            "in growth terms means generation by generation from the seed outward. To line "
            "the spectra up with the record you need the record in the same order: every "
            "node of generation zero, then every node of generation one, left to right, "
            "and so on.</p>",
   "directive": "Return the node values level by level, left to right.",
   "reward": "Lined up, the spectra show the second lineage arriving in generation "
             "four thousand and one — on the same layer as the graft. Not repaired. "
             "Married."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary tree, return the level order "
                "traversal of its nodes' values: level by level, and left to right within "
                "each level.</p>",
   "examples": [
     {"input": "root = [3,9,20,null,null,15,7]", "output": "[[3],[9,20],[15,7]]",
      "explain": None},
     {"input": "root = [1]", "output": "[[1]]", "explain": None},
     {"input": "root = []", "output": "[]", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 2000", "-1000 <= Node.val <= 1000"],
 },
 "starters": {"java": "import java.util.*;\n\n" + jstart("public List<List<Integer>> levelOrder(TreeNode root)"),
              "python": pstart("def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]")},
 "judge": {"kind": "function", "entry": "levelOrder", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 8}},
 "tests": [t({"root": v}, level_order(build(v)), vis) for v, vis in [
     ([3, 9, 20, None, None, 15, 7], True), ([1], True), ([], True),
     ([1, 2, 3, 4, None, None, 5], False), ([1, None, 2, None, 3], False),
     (ser(perfect(5)), False), (LEVEL_RAND, False)]],
 "hints": [
   "Nodes of the same level are exactly the ones a breadth-first search visits "
   "consecutively. A queue gives you that order.",
   "The trick is knowing where one level ends: at the start of each round, the queue holds "
   "exactly one full level — so record its size and process precisely that many nodes.",
   "while queue not empty: size = queue.size(); build a list from the next `size` nodes, "
   "enqueueing their children left then right. Enqueue left before right, or each level "
   "comes out reversed. O(n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "tree-traversal",
 "viz_input": {"root": [3, 9, 20, 4, None, 15, 7, None, 8]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> levelOrder(TreeNode root) {
        List<List<Integer>> out = new ArrayList<>();
        Deque<TreeNode> q = new ArrayDeque<>();
        if (root != null) q.add(root);
        while (!q.isEmpty()) {
            List<Integer> level = new ArrayList<>();
            for (int k = q.size(); k > 0; k--) {
                TreeNode n = q.poll();
                level.add(n.val);
                if (n.left != null) q.add(n.left);
                if (n.right != null) q.add(n.right);
            }
            out.add(level);
        }
        return out;
    }
}""",
   "python": """from collections import deque


class Solution:
    def levelOrder(self, root):
        out, q = [], deque([root] if root else [])
        while q:
            level = []
            for _ in range(len(q)):
                n = q.popleft()
                level.append(n.val)
                if n.left:
                    q.append(n.left)
                if n.right:
                    q.append(n.right)
            out.append(level)
        return out""",
 },
 "wrong": {
   "note": "Enqueues the right child before the left, so each level comes out reversed.",
   "java": """import java.util.*;

class Solution {
    public List<List<Integer>> levelOrder(TreeNode root) {
        List<List<Integer>> out = new ArrayList<>();
        Deque<TreeNode> q = new ArrayDeque<>();
        if (root != null) q.add(root);
        while (!q.isEmpty()) {
            List<Integer> level = new ArrayList<>();
            for (int k = q.size(); k > 0; k--) {
                TreeNode n = q.poll();
                level.add(n.val);
                if (n.right != null) q.add(n.right);
                if (n.left != null) q.add(n.left);
            }
            out.add(level);
        }
        return out;
    }
}""",
 },
},

# ------------------------------------------------------------------ 9
{
 "id": "binary-tree-right-side-view",
 "limits": {"root.nodes": [0, 100], "root[i]": [-100, 100]},
 "story": {
   "title": "The Silhouette",
   "brief": "<p>One more image of the object exists: a silhouette, taken edge-on from the "
            "right. At each generation it shows only the outermost node visible from that "
            "side — which is not always on the right branch. Where the right side is "
            "short, a deep left branch shows through.</p>"
            "<p>Reconstruct what the silhouette should look like, and compare it to the "
            "photograph.</p>",
   "directive": "Return the value of the rightmost node at each level, top to bottom.",
   "reward": "The photograph matches the reconstruction except at one generation, where "
             "a node shows in the silhouette that the record does not contain. Something "
             "is still growing."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary tree, imagine standing on its "
                "right side. Return the values of the nodes you can see, ordered from top "
                "to bottom — the last node of each level.</p>",
   "examples": [
     {"input": "root = [1,2,3,null,5,null,4]", "output": "[1,3,4]", "explain": None},
     {"input": "root = [1,2,3,4,null,null,null,5]", "output": "[1,3,4,5]",
      "explain": "Below level 1 the right side is empty, so the left branch shows."},
     {"input": "root = []", "output": "[]", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 100", "-100 <= Node.val <= 100"],
 },
 "starters": {"java": "import java.util.*;\n\n" + jstart("public List<Integer> rightSideView(TreeNode root)"),
              "python": pstart("def rightSideView(self, root: Optional[TreeNode]) -> List[int]")},
 "judge": {"kind": "function", "entry": "rightSideView", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 8}},
 "tests": [t({"root": v}, right_view(build(v)), vis) for v, vis in [
     ([1, 2, 3, None, 5, None, 4], True), ([1, 2, 3, 4, None, None, None, 5], True), ([], True),
     ([1, None, 3], False), ([1, 2], False), ([1, 2, 3, 4], False),
     (ser(random_tree(100, -100, 100)), False)]],
 "hints": [
   "The node you see from the right at each depth is simply the LAST node of that level.",
   "Do the level-order traversal, and from each level keep only its final element.",
   "Following right pointers alone is the trap — [1,2,3,4] shows 4 at depth 2 even though "
   "it hangs off the left. A DFS that visits right before left and records the first node "
   "seen at each new depth also works. O(n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "tree-traversal",
 "viz_input": {"root": [1, 2, 3, 4, None, None, None, 5], "mode": "right"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public List<Integer> rightSideView(TreeNode root) {
        List<Integer> out = new ArrayList<>();
        Deque<TreeNode> q = new ArrayDeque<>();
        if (root != null) q.add(root);
        while (!q.isEmpty()) {
            TreeNode last = null;
            for (int k = q.size(); k > 0; k--) {
                last = q.poll();
                if (last.left != null) q.add(last.left);
                if (last.right != null) q.add(last.right);
            }
            out.add(last.val);
        }
        return out;
    }
}""",
   "python": """from collections import deque


class Solution:
    def rightSideView(self, root):
        out, q = [], deque([root] if root else [])
        while q:
            for i in range(len(q)):
                n = q.popleft()
                if n.left:
                    q.append(n.left)
                if n.right:
                    q.append(n.right)
            out.append(n.val)
        return out""",
 },
 "wrong": {
   "note": "Follows right children only, missing left-branch nodes that show through.",
   "java": """import java.util.*;

class Solution {
    public List<Integer> rightSideView(TreeNode root) {
        List<Integer> out = new ArrayList<>();
        for (TreeNode n = root; n != null; n = n.right) out.add(n.val);
        return out;
    }
}""",
 },
},

# ------------------------------------------------------------------ 10
{
 "id": "count-good-nodes-in-binary-tree",
 "limits": {"root.nodes": [1, 100000], "root[i]": [-10000, 10000]},
 "story": {
   "title": "Unbroken Growth",
   "brief": "<p>A layer is <em>sound</em> if nothing on the path from the seed down to it "
            "was ever denser than it is — growth that never had to bear more than it could "
            "hold. Count the sound layers.</p>"
            "<p>Comparing a layer with its parent is not enough. It has to hold against the "
            "densest layer anywhere above it on its own line of descent.</p>",
   "directive": "Count nodes X with no greater value on the root-to-X path.",
   "reward": "Sound layers: exactly those of the second lineage, and none of the first. "
             "The original object was failing. Whatever was grafted on saved it."
 },
 "spec": {
   "statement": "<p>Given a binary tree <code>root</code>, a node <code>X</code> is "
                "<strong>good</strong> if no node on the path from the root to "
                "<code>X</code> has a value greater than <code>X</code>'s.</p>"
                "<p>Return the number of good nodes.</p>",
   "examples": [
     {"input": "root = [3,1,4,3,null,1,5]", "output": "4",
      "explain": "Good: the root 3, 4, the lower 3, and 5."},
     {"input": "root = [3,3,null,4,2]", "output": "3", "explain": None},
     {"input": "root = [1]", "output": "1", "explain": "The root is always good."},
   ],
   "constraints": ["1 <= number of nodes <= 10^5", "-10^4 <= Node.val <= 10^4"],
 },
 "starters": {"java": jstart("public int goodNodes(TreeNode root)"),
              "python": pstart("def goodNodes(self, root: TreeNode) -> int")},
 "judge": {"kind": "function", "entry": "goodNodes", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 10}},
 "tests": [t({"root": v}, good_nodes(build(v)), vis) for v, vis in [
     ([3, 1, 4, 3, None, 1, 5], True), ([3, 3, None, 4, 2], True), ([1], True),
     # a node larger than its parent but smaller than its grandparent is NOT good
     ([5, 1, None, 3], False), ([2, None, 4, 10, 8, None, None, 4], False),
     (GOOD_DEEP, False), (GOOD_RAND, False)]],
 "hints": [
   "Whether a node is good depends on one number: the largest value on the path above it.",
   "DFS from the root, passing down the maximum seen so far. A node is good if its value is "
   ">= that maximum; its children receive max(maxSoFar, node.val).",
   "Comparing only with the parent is the bug [5,1,null,3] exists to catch — 3 beats its "
   "parent 1 but not the root 5. Start the root with -infinity (or its own value). O(n); "
   "the 10^5-deep chain needs either a deep stack or an explicit one.",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "good", "root": [3, 1, 4, 3, None, 1, 5]},
 "reference": {
   "java": """class Solution {
    public int goodNodes(TreeNode root) {
        return count(root, Integer.MIN_VALUE);
    }

    private int count(TreeNode n, int maxSoFar) {
        if (n == null) return 0;
        int good = n.val >= maxSoFar ? 1 : 0;
        int m = Math.max(maxSoFar, n.val);
        return good + count(n.left, m) + count(n.right, m);
    }
}""",
   "python": """class Solution:
    def goodNodes(self, root):
        def count(n, max_so_far):
            if n is None:
                return 0
            m = max(max_so_far, n.val)
            return (n.val >= max_so_far) + count(n.left, m) + count(n.right, m)

        return count(root, root.val)""",
 },
 "wrong": {
   "note": "Compares each node with its parent only, not with the path maximum.",
   "java": """class Solution {
    public int goodNodes(TreeNode root) {
        return 1 + count(root.left, root.val) + count(root.right, root.val);
    }

    private int count(TreeNode n, int parent) {
        if (n == null) return 0;
        return (n.val >= parent ? 1 : 0) + count(n.left, n.val) + count(n.right, n.val);
    }
}""",
 },
},

# ------------------------------------------------------------------ 11
{
 "id": "validate-binary-search-tree",
 "limits": {"root.nodes": [1, 10000], "root[i]": [-2 ** 31, 2 ** 31 - 1]},
 "story": {
   "title": "Is It Still Ordered",
   "brief": "<p>The original lineage obeyed a strict law: every layer grown to the left "
            "of a node, anywhere beneath it, is lighter; everything to the right is "
            "heavier. The grafted lineage was meant to respect the same law.</p>"
            "<p>Check the whole record. A layer that sits correctly beside its parent can "
            "still violate an ancestor further up — and the masses span the full range a "
            "32-bit register can hold.</p>",
   "directive": "Return true if the tree is a valid BST (strict ordering).",
   "reward": "It is not. One layer of the graft sits on the wrong side of an ancestor ten "
             "generations up — the only place the two lineages disagree about the law. "
             "Somebody wanted to be able to find the seam."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary tree, determine whether it is "
                "a valid binary search tree:</p>"
                "<ul>"
                "<li>every node in a node's left subtree has a value <strong>strictly "
                "less</strong> than the node's,</li>"
                "<li>every node in its right subtree has a value <strong>strictly "
                "greater</strong>,</li>"
                "<li>and both subtrees are themselves valid BSTs.</li>"
                "</ul>",
   "examples": [
     {"input": "root = [2,1,3]", "output": "true", "explain": None},
     {"input": "root = [5,1,4,null,null,3,6]", "output": "false",
      "explain": "4 is in the right subtree of 5 but is smaller than 5."},
   ],
   "constraints": ["1 <= number of nodes <= 10^4", "-2^31 <= Node.val <= 2^31 - 1"],
 },
 "starters": {"java": jstart("public boolean isValidBST(TreeNode root)"),
              "python": pstart("def isValidBST(self, root: Optional[TreeNode]) -> bool")},
 "judge": {"kind": "function", "entry": "isValidBST", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 10},
           "time_limit_ms": {"java": 20, "python": 1500}},
 "tests": [t({"root": v}, valid_bst(build(v)), vis) for v, vis in [
     ([2, 1, 3], True), ([5, 1, 4, None, None, 3, 6], True),
     # 3 is fine beside its parent 6, but violates the root 5
     ([5, 4, 6, None, None, 3, 7], False),
     ([2, 2, 2], False), ([1, 1], False),
     ([2147483647], False), ([-2147483648, None, 2147483647], False),
     ([-2147483648, -2147483648], False),
     (VALID_BIG, False), (VALID_BAD, False), (VALID_SKEW, False)]],
 "hints": [
   "Comparing each node with its children is not enough: the rule is about ALL "
   "descendants. [5,4,6,null,null,3,7] passes every parent/child check and still fails.",
   "Pass a valid range down the tree. The root may be anything; its left child must be "
   "below the root's value; that child's right child must be between the child and the "
   "root — each step narrows the window.",
   "valid(node, lo, hi): lo < node.val < hi, then recurse (left, lo, node.val) and (right, "
   "node.val, hi). Values reach Integer.MIN_VALUE / MAX_VALUE, so int sentinels collide "
   "with real values — use long, or null for 'unbounded'. An in-order traversal that checks "
   "the sequence is strictly increasing also works. O(n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "validate", "root": [5, 4, 6, None, None, 3, 7]},
 "reference": {
   "java": """class Solution {
    public boolean isValidBST(TreeNode root) {
        return valid(root, Long.MIN_VALUE, Long.MAX_VALUE);
    }

    private boolean valid(TreeNode n, long lo, long hi) {
        if (n == null) return true;
        if (n.val <= lo || n.val >= hi) return false;
        return valid(n.left, lo, n.val) && valid(n.right, n.val, hi);
    }
}""",
   "python": """class Solution:
    def isValidBST(self, root):
        def valid(n, lo, hi):
            if n is None:
                return True
            if not lo < n.val < hi:
                return False
            return valid(n.left, lo, n.val) and valid(n.right, n.val, hi)

        return valid(root, float("-inf"), float("inf"))""",
 },
 "wrong": {
   "note": "Checks each node only against its immediate children.",
   "java": """class Solution {
    public boolean isValidBST(TreeNode root) {
        if (root == null) return true;
        if (root.left != null && root.left.val >= root.val) return false;
        if (root.right != null && root.right.val <= root.val) return false;
        return isValidBST(root.left) && isValidBST(root.right);
    }
}""",
 },
 "slow": {
   "note": "Correct, but recomputes subtree min/max at every node: O(n^2) on a skewed tree.",
   "java": """class Solution {
    public boolean isValidBST(TreeNode root) {
        if (root == null) return true;
        if (root.left != null && max(root.left) >= root.val) return false;
        if (root.right != null && min(root.right) <= root.val) return false;
        return isValidBST(root.left) && isValidBST(root.right);
    }

    private int max(TreeNode n) {
        int m = n.val;
        if (n.left != null) m = Math.max(m, max(n.left));
        if (n.right != null) m = Math.max(m, max(n.right));
        return m;
    }

    private int min(TreeNode n) {
        int m = n.val;
        if (n.left != null) m = Math.min(m, min(n.left));
        if (n.right != null) m = Math.min(m, min(n.right));
        return m;
    }
}""",
 },
},

# ------------------------------------------------------------------ 12
{
 "id": "kth-smallest-element-in-a-bst",
 "limits": {"root.nodes": [1, 10000], "root[i]": [0, 10000], "k": [1, 10000]},
 "story": {
   "title": "The Kth Layer",
   "brief": "<p>Spectroscopy can only date the layers by mass rank. Hand them the "
            "<em>k</em>th lightest layer of the original lineage and they will tell you "
            "when it grew.</p>"
            "<p>The lineage is ordered by mass, so the ranking is already in the structure "
            "— if you read it in the right order, and stop as soon as you reach k.</p>",
   "directive": "Return the kth smallest value (1-indexed) in the BST.",
   "reward": "The 7,777th layer grew four centuries ago — the same decade the Trisolaran "
             "catalogue began watching our sun. The object was started the year they "
             "first looked."
 },
 "spec": {
   "statement": "<p>Given the <code>root</code> of a binary search tree and an integer "
                "<code>k</code>, return the <code>k</code><sup>th</sup> smallest value "
                "(1-indexed) of all the values in the tree.</p>",
   "examples": [
     {"input": "root = [3,1,4,null,2], k = 1", "output": "1", "explain": None},
     {"input": "root = [5,3,6,2,4,null,null,1], k = 3", "output": "3", "explain": None},
   ],
   "constraints": ["1 <= k <= n <= 10^4", "0 <= Node.val <= 10^4"],
 },
 "starters": {"java": jstart("public int kthSmallest(TreeNode root, int k)"),
              "python": pstart("def kthSmallest(self, root: Optional[TreeNode], k: int) -> int")},
 "judge": {"kind": "function", "entry": "kthSmallest", "args": ["root", "k"],
           "arg_types": {"root": "tree", "k": "int"}, "compare": "exact",
           "timeout": {"java": 8, "python": 8}},
 "tests": [t({"root": v, "k": k}, inorder(build(v))[k - 1], vis) for v, k, vis in [
     ([3, 1, 4, None, 2], 1, True), ([5, 3, 6, 2, 4, None, None, 1], 3, True),
     ([1], 1, False), ([2, 1, 3], 3, False), ([5, 3, 6, 2, 4, None, None, 1], 6, False),
     (KTH_BIG, KTH_K, False), (KTH_BIG, 1, False), (KTH_BIG, 10000, False)]],
 "hints": [
   "An in-order traversal of a BST (left, node, right) visits the values in sorted order.",
   "So the answer is the kth node an in-order traversal visits — you can stop the moment "
   "you get there instead of traversing everything.",
   "Iterative in-order with an explicit stack: push the left spine, pop a node, decrement "
   "k, return when k hits 0, then move to the popped node's right child. O(h + k) time. "
   "Walking right-to-left gives the kth LARGEST — the usual mix-up.",
 ],
 "complexity": {"time": "O(h + k)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "kth", "root": [5, 3, 6, 2, 4, None, None, 1], "k": 3},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int kthSmallest(TreeNode root, int k) {
        Deque<TreeNode> st = new ArrayDeque<>();
        TreeNode cur = root;
        while (cur != null || !st.isEmpty()) {
            while (cur != null) {
                st.push(cur);
                cur = cur.left;
            }
            cur = st.pop();
            if (--k == 0) return cur.val;
            cur = cur.right;
        }
        return -1;
    }
}""",
   "python": """class Solution:
    def kthSmallest(self, root, k):
        stack, cur = [], root
        while stack or cur:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            k -= 1
            if k == 0:
                return cur.val
            cur = cur.right""",
 },
 "wrong": {
   "note": "Traverses right-to-left, returning the kth largest.",
   "java": """import java.util.*;

class Solution {
    public int kthSmallest(TreeNode root, int k) {
        Deque<TreeNode> st = new ArrayDeque<>();
        TreeNode cur = root;
        while (cur != null || !st.isEmpty()) {
            while (cur != null) { st.push(cur); cur = cur.right; }
            cur = st.pop();
            if (--k == 0) return cur.val;
            cur = cur.left;
        }
        return -1;
    }
}""",
 },
},

# ------------------------------------------------------------------ 13
{
 "id": "construct-binary-tree-from-preorder-and-inorder-traversal",
 "limits": {"preorder.length": [1, 3000], "inorder.length": [1, 3000],
            "preorder[i]": [-3000, 3000], "inorder[i]": [-3000, 3000]},
 "story": {
   "title": "Reconstruct the Lineage",
   "brief": "<p>This is the job your director gave you. Two scans of a second object — "
            "found drifting near the first — survived: a pre-order scan, which lists "
            "each layer before everything grown from it, and an in-order scan, which lists "
            "everything grown to a layer's left, then the layer, then everything to its "
            "right.</p>"
            "<p>Neither scan alone determines the structure. Together, with every layer's "
            "mass unique, they determine it exactly.</p>",
   "directive": "Build the tree from its preorder and inorder traversals.",
   "reward": "Rebuilt. The second object has the same lineage as the first, generation "
             "for generation — except that it stops at generation four thousand. It is "
             "the first object's twin, abandoned before the graft. Someone tried this "
             "twice."
 },
 "spec": {
   "statement": "<p>Given two integer arrays <code>preorder</code> and "
                "<code>inorder</code>, the preorder and inorder traversals of the same "
                "binary tree, construct and return the tree.</p>"
                "<p>All values are unique.</p>",
   "examples": [
     {"input": "preorder = [3,9,20,15,7], inorder = [9,3,15,20,7]",
      "output": "[3,9,20,null,null,15,7]", "explain": None},
     {"input": "preorder = [-1], inorder = [-1]", "output": "[-1]", "explain": None},
   ],
   "constraints": ["1 <= preorder.length <= 3000", "inorder.length == preorder.length",
                   "-3000 <= values <= 3000", "all values unique",
                   "both arrays describe the same tree"],
 },
 "starters": {"java": "import java.util.*;\n\n" + jstart("public TreeNode buildTree(int[] preorder, int[] inorder)"),
              "python": pstart("def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]")},
 "judge": {"kind": "function", "entry": "buildTree", "args": ["preorder", "inorder"],
           "arg_types": {"preorder": "int[]", "inorder": "int[]"}, "ret": "tree",
           "compare": "exact", "timeout": {"java": 8, "python": 8}},
 "tests": [t({"preorder": preorder(build(v)), "inorder": inorder(build(v))}, ser(build(v)), vis)
           for v, vis in [([3, 9, 20, None, None, 15, 7], True), ([-1], True),
                          ([1, 2], False), ([1, None, 2], False), ([4, 2, 6, 1, 3, 5, 7], False),
                          ([1, 2, None, 3, None, 4], False)]] + [
     t({"preorder": BUILD_PRE, "inorder": BUILD_IN}, BUILD_OUT),
     t({"preorder": BUILD_SKEW[0], "inorder": BUILD_SKEW[1]}, BUILD_SKEW[2]),
 ],
 "hints": [
   "Preorder's first element is always the root. Find that value in inorder: everything "
   "before it is the left subtree, everything after it the right subtree.",
   "That split tells you how many nodes the left subtree has — and therefore which slice of "
   "preorder belongs to it. Recurse on both halves.",
   "Map each value to its inorder index once (O(1) lookups instead of scanning), and walk "
   "preorder with a single moving pointer, building LEFT before RIGHT because that is the "
   "order preorder lists them in. O(n) time.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "tree-traversal", "viz_input": {"mode": "build", "preorder": [3, 9, 20, 15, 7], "inorder": [9, 3, 15, 20, 7]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    private final Map<Integer, Integer> idx = new HashMap<>();
    private int next = 0;

    public TreeNode buildTree(int[] preorder, int[] inorder) {
        for (int i = 0; i < inorder.length; i++) idx.put(inorder[i], i);
        return build(preorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] preorder, int lo, int hi) {
        if (lo > hi) return null;
        TreeNode n = new TreeNode(preorder[next++]);
        int mid = idx.get(n.val);
        n.left = build(preorder, lo, mid - 1);
        n.right = build(preorder, mid + 1, hi);
        return n;
    }
}""",
   "python": """class Solution:
    def buildTree(self, preorder, inorder):
        idx = {v: i for i, v in enumerate(inorder)}
        values = iter(preorder)

        def build(lo, hi):
            if lo > hi:
                return None
            n = TreeNode(next(values))
            mid = idx[n.val]
            n.left = build(lo, mid - 1)
            n.right = build(mid + 1, hi)
            return n

        return build(0, len(inorder) - 1)""",
 },
 "wrong": {
   "note": "Builds the right subtree before the left while consuming preorder in order.",
   "java": """import java.util.*;

class Solution {
    private final Map<Integer, Integer> idx = new HashMap<>();
    private int next = 0;

    public TreeNode buildTree(int[] preorder, int[] inorder) {
        for (int i = 0; i < inorder.length; i++) idx.put(inorder[i], i);
        return build(preorder, 0, inorder.length - 1);
    }

    private TreeNode build(int[] preorder, int lo, int hi) {
        if (lo > hi || next >= preorder.length) return null;
        TreeNode n = new TreeNode(preorder[next++]);
        int mid = idx.get(n.val);
        n.right = build(preorder, mid + 1, hi);
        n.left = build(preorder, lo, mid - 1);
        return n;
    }
}""",
 },
},

# ------------------------------------------------------------------ 14 (BOSS)
{
 "id": "binary-tree-maximum-path-sum",
 "limits": {"root.nodes": [1, 30000], "root[i]": [-1000, 1000]},
 "story": {
   "title": "The Strongest Line",
   "brief": "<p>Every layer has a binding energy, positive or negative. A filament through "
            "the structure — any path, between any two layers, never visiting one twice — "
            "carries the sum of the energies along it.</p>"
            "<p>Find the strongest filament. It need not touch the seed or end at a tip. "
            "Some layers carry negative energy and the strongest line will step around "
            "them — and if every layer is negative, the strongest line is a single "
            "layer.</p>",
   "directive": "Return the maximum sum of any non-empty path in the tree.",
   "reward": "The strongest filament runs through the graft seam and nowhere else. The "
             "two lineages are holding each other together. Take either away and the "
             "object comes apart."
 },
 "spec": {
   "statement": "<p>A <strong>path</strong> in a binary tree is a sequence of nodes where "
                "each adjacent pair is connected by an edge, and no node appears more than "
                "once. A path need not pass through the root. Its <strong>path sum</strong> "
                "is the sum of its node values.</p>"
                "<p>Given the <code>root</code> of a binary tree, return the maximum path "
                "sum of any <strong>non-empty</strong> path.</p>",
   "examples": [
     {"input": "root = [1,2,3]", "output": "6", "explain": "The path 2 → 1 → 3."},
     {"input": "root = [-10,9,20,null,null,15,7]", "output": "42",
      "explain": "The path 15 → 20 → 7."},
   ],
   "constraints": ["1 <= number of nodes <= 3 * 10^4", "-1000 <= Node.val <= 1000"],
 },
 "starters": {"java": jstart("public int maxPathSum(TreeNode root)"),
              "python": pstart("def maxPathSum(self, root: Optional[TreeNode]) -> int")},
 "judge": {"kind": "function", "entry": "maxPathSum", "args": ["root"],
           "arg_types": {"root": "tree"}, "compare": "exact", "timeout": {"java": 8, "python": 10}},
 "tests": [t({"root": v}, max_path(build(v)), vis) for v, vis in [
     ([1, 2, 3], True), ([-10, 9, 20, None, None, 15, 7], True), ([-3], False),
     ([-1, -2, -3], False), ([2, -1], False), ([1, -2, 3], False),
     ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], False),
     ([9, 6, -3, None, None, -6, 2, None, None, 2, None, -6, -6, -6], False),
     (PATH_RAND, False), (PATH_DEEP, False)]],
 "hints": [
   "Every path has a single highest node where it 'turns'. The best path turning at a node "
   "is node.val plus the best downward chain on the left plus the best on the right.",
   "Compute, for each node, the best downward chain starting at it — node.val + max(0, "
   "left chain, right chain) — bottom-up. A negative chain is better dropped, hence the 0.",
   "One post-order DFS returns the best downward chain and updates a global best with "
   "node.val + max(0, L) + max(0, R). Initialise best to -infinity (or the root's value), "
   "not 0 — an all-negative tree's answer is its largest single node. You may only return "
   "ONE side upward: a path cannot fork. O(n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(h)"},
 "viz": "tree-traversal", "viz_input": {"mode": "maxpath", "root": [-10, 9, 20, None, None, 15, 7]},
 "reference": {
   "java": """class Solution {
    private int best = Integer.MIN_VALUE;

    public int maxPathSum(TreeNode root) {
        gain(root);
        return best;
    }

    private int gain(TreeNode n) {
        if (n == null) return 0;
        int l = Math.max(0, gain(n.left));
        int r = Math.max(0, gain(n.right));
        best = Math.max(best, n.val + l + r);
        return n.val + Math.max(l, r);
    }
}""",
   "python": """class Solution:
    def maxPathSum(self, root):
        best = root.val

        def gain(n):
            nonlocal best
            if n is None:
                return 0
            l = max(gain(n.left), 0)
            r = max(gain(n.right), 0)
            best = max(best, n.val + l + r)
            return n.val + max(l, r)

        gain(root)
        return best""",
 },
 "wrong": {
   "note": "Starts the running best at 0, so an all-negative tree returns 0.",
   "java": """class Solution {
    private int best = 0;

    public int maxPathSum(TreeNode root) {
        gain(root);
        return best;
    }

    private int gain(TreeNode n) {
        if (n == null) return 0;
        int l = Math.max(0, gain(n.left));
        int r = Math.max(0, gain(n.right));
        best = Math.max(best, n.val + l + r);
        return n.val + Math.max(l, r);
    }
}""",
 },
},

# ------------------------------------------------------------------ 15 (BOSS)
{
 "id": "serialize-and-deserialize-binary-tree",
 "limits": {"root.nodes": [0, 10000], "root[i]": [-1000, 1000]},
 "story": {
   "title": "Send It Home",
   "brief": "<p>The reconstructed lineage has to go to the Council's archive over a link "
            "that carries only text. Design the encoding yourself: turn the structure into "
            "a string, and turn that string back into an identical structure on the far "
            "side.</p>"
            "<p>The far side shares nothing with you — not memory, not state, not a single "
            "object. Whatever you send is all it gets. And the record you are sending is "
            "ten thousand generations deep.</p>",
   "directive": "Implement serialize and deserialize so that a tree survives the round trip.",
   "reward": "Archived, intact, ten thousand generations. Thirty seconds later the "
             "archive logs an access from a terminal that has not existed since 1971. "
             "Whatever is in the Council's network now knows exactly how much you know."
 },
 "spec": {
   "statement": "<p>Design an algorithm to serialize a binary tree into a string, and to "
                "deserialize that string back into the original tree structure.</p>"
                "<p>Implement <code>Codec</code> with "
                "<code>String serialize(TreeNode root)</code> and "
                "<code>TreeNode deserialize(String data)</code>. Any format is allowed, as "
                "long as <code>deserialize(serialize(root))</code> reproduces the tree.</p>"
                "<p>As on LeetCode, the two calls are made on <strong>separate</strong> "
                "Codec instances. After the round trip the judge negates every value in "
                "the <em>original</em> tree before checking your result — so returning the "
                "original instead of rebuilding it shows up as a tree of negated "
                "values.</p>",
   "examples": [
     {"input": "root = [1,2,3,null,null,4,5]", "output": "[1,2,3,null,null,4,5]",
      "explain": None},
     {"input": "root = []", "output": "[]", "explain": None},
   ],
   "constraints": ["0 <= number of nodes <= 10^4", "-1000 <= Node.val <= 1000"],
 },
 "starters": {
   "java": TREE_JAVA_DOC + "import java.util.*;\n\npublic class Codec {\n\n    // Encodes a tree to a single string.\n    public String serialize(TreeNode root) {\n        \n    }\n\n    // Decodes your encoded data to tree.\n    public TreeNode deserialize(String data) {\n        \n    }\n}",
   "python": TREE_PY_DOC + "class Codec:\n\n    def serialize(self, root: Optional[TreeNode]) -> str:\n        pass\n\n    def deserialize(self, data: str) -> Optional[TreeNode]:\n        pass",
 },
 "judge": {"kind": "roundtrip", "design_class": "Codec", "chain": ["serialize", "deserialize"],
           "args": ["root"], "arg_types": {"root": "tree"}, "ret": "tree",
           "fresh_instances": True, "alias_probe": "tree",
           "compare": "custom:serialize_deserialize_roundtrip", "timeout": {"java": 8, "python": 10}},
 "tests": [t({"root": v}, ser(build(v)), vis) for v, vis in [
     ([1, 2, 3, None, None, 4, 5], True), ([], True), ([1], False), ([-1000, 1000], False),
     ([1, None, 2, None, 3], False), ([0, 0, 0, 0, None, None, 0], False),
     (CODEC_SKEW, False), (CODEC_RAND, False)]],
 "hints": [
   "A traversal alone is ambiguous — many trees share a preorder. What makes a "
   "traversal reversible is recording where the children are MISSING.",
   "Write a preorder (or level-order) traversal that emits a marker such as '#' for every "
   "null child. Deserialising then reads the tokens back in the same order, and each '#' "
   "tells you a branch has ended.",
   "Use a StringBuilder (string += is O(n^2) on a long tree) and a delimiter between "
   "tokens. Level-order with an explicit queue avoids recursion depth trouble on the "
   "10^4-deep case; recursive preorder works if your stack is deep enough. Stashing the "
   "original tree in a field fails here — the two calls run on different instances and "
   "the original is checked afterwards.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "tree-traversal", "viz_input": {"mode": "codec", "root": [1, 2, 3, None, None, 4, 5]},
 "reference": {
   "java": """import java.util.*;

public class Codec {

    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        Deque<TreeNode> q = new LinkedList<>();
        q.add(root);
        while (!q.isEmpty()) {
            TreeNode n = q.poll();
            if (n == null) {
                sb.append("#,");
                continue;
            }
            sb.append(n.val).append(',');
            q.add(n.left);
            q.add(n.right);
        }
        return sb.toString();
    }

    public TreeNode deserialize(String data) {
        String[] tok = data.split(",");
        if (tok[0].equals("#")) return null;
        TreeNode root = new TreeNode(Integer.parseInt(tok[0]));
        Deque<TreeNode> q = new ArrayDeque<>();
        q.add(root);
        int i = 1;
        while (!q.isEmpty()) {
            TreeNode n = q.poll();
            if (!tok[i].equals("#")) {
                n.left = new TreeNode(Integer.parseInt(tok[i]));
                q.add(n.left);
            }
            i++;
            if (!tok[i].equals("#")) {
                n.right = new TreeNode(Integer.parseInt(tok[i]));
                q.add(n.right);
            }
            i++;
        }
        return root;
    }
}""",
   "python": """from collections import deque


class Codec:

    def serialize(self, root):
        out, q = [], deque([root])
        while q:
            n = q.popleft()
            if n is None:
                out.append("#")
                continue
            out.append(str(n.val))
            q.append(n.left)
            q.append(n.right)
        return ",".join(out)

    def deserialize(self, data):
        tok = data.split(",")
        if tok[0] == "#":
            return None
        root = TreeNode(int(tok[0]))
        q, i = deque([root]), 1
        while q:
            n = q.popleft()
            if tok[i] != "#":
                n.left = TreeNode(int(tok[i]))
                q.append(n.left)
            i += 1
            if tok[i] != "#":
                n.right = TreeNode(int(tok[i]))
                q.append(n.right)
            i += 1
        return root""",
 },
 "wrong": {
   "note": "Drops the null markers, so deserialise has to guess the shape and rebuilds "
           "every tree as a complete one.",
   "java": """import java.util.*;

public class Codec {

    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        Deque<TreeNode> q = new ArrayDeque<>();
        if (root != null) q.add(root);
        while (!q.isEmpty()) {
            TreeNode n = q.poll();
            sb.append(n.val).append(',');
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        return sb.toString();
    }

    public TreeNode deserialize(String data) {
        if (data.isEmpty()) return null;
        String[] tok = data.split(",");
        TreeNode[] nodes = new TreeNode[tok.length];
        for (int i = 0; i < tok.length; i++) nodes[i] = new TreeNode(Integer.parseInt(tok[i]));
        for (int i = 0; i < tok.length; i++) {
            if (2 * i + 1 < tok.length) nodes[i].left = nodes[2 * i + 1];
            if (2 * i + 2 < tok.length) nodes[i].right = nodes[2 * i + 2];
        }
        return nodes[0];
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "DROPLET LINEAGE",
 "title": "End of Chapter Seven",
 "text": "Here is what the growth record says, now that it has been read generation by "
         "generation:\n\n"
         "The object was begun four centuries ago, the year the Trisolaran catalogue first "
         "turned toward our sun. It was tended for ten thousand generations. Around "
         "generation four thousand it was failing — and a second lineage, from somewhere "
         "else, was grafted onto it. The graft is what holds it together now. Its twin, "
         "abandoned before the graft, is still drifting nearby.\n\n"
         "It is not a weapon. Weapons are not grafted from two parents.\n\n"
         "It is a seed bank. Two civilisations' worth, braided into one hull, launched "
         "toward the only other world either of them knew had water.\n\n"
         "And something in the Council's network has known all of this since 1971. It "
         "read your archive thirty seconds after you filed it.\n\n"
         "In the morning a priority order arrives on your terminal, signed with a key that "
         "should not exist. You are to compute a broadcast schedule: four hundred inhabited "
         "systems, one transmitter, and a list of which to tell first. The order calls it "
         "deterrence.\n\n"
         "It does not say what is being deterred."
}

if __name__ == "__main__":
    apply(7, MISSIONS, cinematic=CINEMATIC)
