"""Generates Main.java for a test suite, then compiles and runs it.

Java never parses JSON here: test data is emitted as Java *literals*, and
results come back through Json.write(). Comparison stays in Python, so both
language paths share one definition of correctness.
"""
from __future__ import annotations

import json

# ---------------------------------------------------------------- literals

_ESCAPES = {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def jstr(s):
    out = ['"']
    for ch in str(s):
        if ch in _ESCAPES:
            out.append(_ESCAPES[ch])
        elif ord(ch) < 0x20:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def jchar(c):
    c = str(c)
    if c == "'":
        return "'\\''"
    if c == "\\":
        return "'\\\\'"
    if c == "\n":
        return "'\\n'"
    return f"'{c}'"


def _num(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return repr(v)


def _flat(values, fmt):
    return "{" + ",".join(fmt(v) for v in values) + "}"


def _boxed_int(v):
    return "null" if v is None else str(v)


# javac caps a method at 64KB of bytecode, so a large array initialiser fails to
# compile with "code too large". Stress cases are exactly what enforce intended
# complexity, so anything above this many elements spills to a flat side file
# read back by Bulk.java. Well under the limit, measured empirically.
SPILL_THRESHOLD = 1200

BULK_READER = {
    "tree": "Bulk.tree",
    "string": "Bulk.text",
    "int[]": "Bulk.ints", "long[]": "Bulk.longs", "double[]": "Bulk.doubles",
    "string[]": "Bulk.strings", "int[][]": "Bulk.intGrid", "char[][]": "Bulk.charGrid",
    "char[]": "Bulk.chars",
    "List<Integer>": "Bulk.intList", "List<String>": "Bulk.stringList",
    "linked": "Bulk.list",
}


def _cells(v):
    """Rough element count, used to decide whether an argument must spill.

    Strings count their characters: javac caps a String constant at 64KB, which
    a stress case blows through long before an array would hit the method limit.
    """
    if isinstance(v, str):
        return len(v)
    if not isinstance(v, (list, tuple)):
        return 0
    if v and isinstance(v[0], (list, tuple)):
        return sum(len(r) for r in v)
    return len(v)


def _esc_line(s):
    return (str(s).replace("\\", "\\\\").replace("\n", "\\n")
            .replace("\r", "\\r").replace("\t", "\\t"))


def _spill_body(type_name, v):
    """Flat on-disk form for one bulk argument."""
    if type_name == "string":
        return v
    if type_name == "tree":
        return ",".join("null" if x is None else str(x) for x in v)
    if type_name in ("int[]", "long[]", "double[]", "List<Integer>", "linked"):
        return ",".join(str(x) for x in v)
    if type_name == "int[][]":
        return "\n".join(",".join(str(x) for x in row) for row in v)
    if type_name in ("string[]", "List<String>"):
        return "\n".join(_esc_line(x) for x in v)
    if type_name == "char[][]":
        return "\n".join(_esc_line("".join(row)) for row in v)
    if type_name == "char[]":
        return _esc_line("".join(v))
    raise KeyError(type_name)


# Declared Java type for a local, and the literal that initialises it.
DECL = {
    "int": "int", "long": "long", "double": "double", "bool": "boolean",
    "string": "String", "char": "char",
    "int[]": "int[]", "long[]": "long[]", "double[]": "double[]",
    "bool[]": "boolean[]", "char[]": "char[]", "string[]": "String[]",
    "int[][]": "int[][]", "char[][]": "char[][]", "string[][]": "String[][]",
    "List<Integer>": "List<Integer>", "List<String>": "List<String>",
    "List<List<Integer>>": "List<List<Integer>>",
    "List<List<String>>": "List<List<String>>",
    "linked": "ListNode", "linked_cyclic": "ListNode", "linked[]": "ListNode[]",
    "tree": "TreeNode", "graph": "GraphNode", "random_list": "RandomNode",
}


def lit(type_name, v):
    """Java literal for one argument of the given declared type."""
    if type_name in ("int", "long"):
        return f"{v}L" if type_name == "long" else str(v)
    if type_name == "double":
        return _num(float(v))
    if type_name == "bool":
        return "true" if v else "false"
    if type_name == "string":
        return jstr(v)
    if type_name == "char":
        return jchar(v)

    if type_name == "int[]":
        return "new int[]" + _flat(v, str)
    if type_name == "long[]":
        return "new long[]" + _flat(v, lambda x: f"{x}L")
    if type_name == "double[]":
        return "new double[]" + _flat(v, lambda x: _num(float(x)))
    if type_name == "bool[]":
        return "new boolean[]" + _flat(v, lambda x: "true" if x else "false")
    if type_name == "char[]":
        return "new char[]" + _flat(v, jchar)
    if type_name == "string[]":
        return "new String[]" + _flat(v, jstr)

    if type_name == "int[][]":
        return "new int[][]{" + ",".join(_flat(r, str) for r in v) + "}"
    if type_name == "char[][]":
        return "new char[][]{" + ",".join(_flat(r, jchar) for r in v) + "}"
    if type_name == "string[][]":
        return "new String[][]{" + ",".join(_flat(r, jstr) for r in v) + "}"

    if type_name == "List<Integer>":
        return _arraylist(", ".join(str(x) for x in v))
    if type_name == "List<String>":
        return _arraylist(", ".join(jstr(x) for x in v))
    # Nested lists go through an array literal: javac's generic inference over a few
    # hundred nested List.of(...) calls took ~6 s to compile (Reconstruct Itinerary).
    if type_name == "List<List<Integer>>":
        return "Bulk.intLists(new int[][]{" + ",".join(_flat(r, str) for r in v) + "})"
    if type_name == "List<List<String>>":
        return "Bulk.stringLists(new String[][]{" + ",".join(_flat(r, jstr) for r in v) + "})"

    if type_name == "linked":
        return "ListNode.build(new int[]" + _flat(v, str) + ")"
    if type_name == "linked_cyclic":
        vals = v.get("vals", [])
        pos = v.get("pos", -1)
        return f"ListNode.buildCyclic(new int[]{_flat(vals, str)}, {pos})"
    if type_name == "linked[]":
        inner = ",".join("ListNode.build(new int[]" + _flat(r, str) + ")" for r in v)
        return "new ListNode[]{" + inner + "}"
    if type_name == "tree":
        return "TreeNode.build(new Integer[]" + _flat(v, _boxed_int) + ")"
    if type_name == "graph":
        return "GraphNode.build(new int[][]{" + ",".join(_flat(r, str) for r in v) + "})"
    if type_name == "random_list":
        rows = ",".join(_flat([p[0], -1 if p[1] is None else p[1]], str) for p in v)
        return "RandomNode.build(new int[][]{" + rows + "})"

    raise KeyError(f"no Java literal rule for arg type {type_name!r}")


def _arraylist(inner):
    return f"new ArrayList<>(List.of({inner}))" if inner else "new ArrayList<>()"


# Design tests with more ops than this run from a spilled file via OpsRunner.run.
DESIGN_SPILL_OPS = 200


def _op_token(v):
    """One tagged op argument, matching Bulk.arg() on the Java side."""
    if v is None:
        return "n"
    if isinstance(v, bool):
        return "b1" if v else "b0"
    if isinstance(v, int):
        return f"i{v}"
    if isinstance(v, float):
        return f"d{v!r}"
    if isinstance(v, str):
        return "s" + _esc_line(v)
    if isinstance(v, list) and all(isinstance(x, int) and not isinstance(x, bool) for x in v):
        return "a" + ",".join(str(x) for x in v)
    raise TypeError(f"cannot encode {v!r} as a spilled op argument")


def _op_line(op, args):
    return "\t".join([op] + [_op_token(a) for a in args])


def boxed(v):
    """Object literal for design-problem op arguments."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return _num(v)
    if isinstance(v, str):
        return jstr(v)
    if isinstance(v, list):
        if all(isinstance(x, int) and not isinstance(x, bool) for x in v):
            return "new int[]" + _flat(v, str)
        if all(isinstance(x, str) for x in v):
            return "new String[]" + _flat(v, jstr)
        if all(isinstance(x, list) for x in v):
            return "new int[][]{" + ",".join(_flat(r, str) for r in v) + "}"
        return _arraylist(", ".join(boxed(x) for x in v))
    raise TypeError(f"cannot box {v!r} for a Java op argument")


# ----------------------------------------------------------------- codegen

EMIT_OK = ('System.out.println("{\\"i\\":" + I + ",\\"ok\\":true,\\"ms\\":" + MS '
           '+ ",\\"v\\":" + Json.write(R) + "}"); System.out.flush();')


def _args_block(spec, test, indent="            ", spills=None, tid=0):
    """Local declarations for one test, in call order.

    Oversized arguments are written to `spills` and read back via Bulk rather
    than inlined, so a stress case cannot break javac's 64KB method limit.
    """
    types = spec.get("arg_types", {})
    raw = test.get("in", {})
    refs = spec.get("ref_args") or {}
    lines, names = [], []
    for name in spec.get("args", []):
        if name in refs:
            # A reference INTO another argument (LCA's p and q point at nodes of
            # root): keep its place in the call order, declare it once the
            # structure it points into exists — see the ref_args loop below.
            names.append(name)
            continue
        t = types.get(name)
        if t is None:
            raise KeyError(f"arg {name!r} has no arg_type")
        val = raw.get(name)
        if t == "random_list" and spec.get("node_class") == "random":
            pairs = [[p[0], -1 if p[1] is None else p[1]] for p in (val or [])]
            if spills is not None and 2 * len(pairs) > SPILL_THRESHOLD:
                fname = f"bulk_{tid}_{name}.txt"
                spills[fname] = _spill_body("int[][]", pairs)
                src = f'Bulk.intGrid("{fname}")'
            else:
                src = lit("int[][]", pairs)
            lines.append(f"{indent}Node {name} = __buildRandom({src});")
            names.append(name)
            continue
        if t == "graph" and spec.get("node_class") == "graph":
            adj = val or []
            if spills is not None and _cells(adj) + len(adj) > SPILL_THRESHOLD:
                fname = f"bulk_{tid}_{name}.txt"
                # Count-prefixed: a node with no neighbours is a blank line, which
                # intGrid's strip() would drop at either end.
                spills[fname] = f"{len(adj)}\n" + "\n".join(",".join(str(x) for x in r) for r in adj)
                src = f'Bulk.intRows("{fname}")'
            else:
                src = lit("int[][]", adj)
            lines.append(f"{indent}Node {name} = __buildGraph({src});")
            names.append(name)
            continue
        if t == "linked_cyclic" and spills is not None and len(val.get("vals", [])) > SPILL_THRESHOLD:
            fname = f"bulk_{tid}_{name}.txt"
            spills[fname] = ",".join(str(x) for x in val["vals"])
            lines.append(f'{indent}ListNode {name} = ListNode.buildCyclic(Bulk.ints("{fname}"), '
                         f'{val.get("pos", -1)});')
            names.append(name)
            continue
        if t == "linked[]" and spills is not None and (_cells(val) + len(val)) > SPILL_THRESHOLD:
            fname = f"bulk_{tid}_{name}.txt"
            spills[fname] = f"{len(val)}\n" + "\n".join(",".join(str(x) for x in r) for r in val)
            lines.append(f'{indent}ListNode[] {name} = Bulk.lists("{fname}");')
            names.append(name)
            continue
        if spills is not None and t in BULK_READER and _cells(val) > SPILL_THRESHOLD:
            fname = f"bulk_{tid}_{name}.txt"
            spills[fname] = _spill_body(t, val)
            lines.append(f'{indent}{DECL[t]} {name} = {BULK_READER[t]}("{fname}");')
        else:
            lines.append(f"{indent}{DECL[t]} {name} = {lit(t, val)};")
        names.append(name)

    for name, kind in (spec.get("ref_args") or {}).items():
        if kind == "tree_ref":
            root = spec.get("ref_root", "root")
            lines.append(f"{indent}TreeNode {name} = TreeNode.find({root}, {raw.get(name)});")
    order = spec.get("call_args") or names
    return "\n".join(lines), order


def _test_method(spec, test, i, spills=None):
    kind = spec.get("kind", "function")
    entry = spec.get("entry")
    body = [f"    static void t{i}() {{", "        try {"]

    if kind == "design" and spills is not None and len(test["ops"]) > DESIGN_SPILL_OPS:
        # Long op sequences are what make a design problem's complexity testable,
        # and they cannot be inlined (javac's 64 KB method limit). Spill them;
        # parsing, method resolution and argument coercion all happen in
        # OpsRunner.prepare BEFORE the timer, so the clock measures only the
        # user's calls.
        cls = spec["design_class"]
        fname = f"bulk_{i}_ops.txt"
        spills[fname] = "\n".join(_op_line(op, args) for op, args in zip(test["ops"], test["args"]))
        body.append(f'            List<Object[]> __dfOps = Bulk.ops("{fname}");')
        body.append(f'            OpsRunner.Plan __dfPlan = OpsRunner.prepare({cls}.class, "{cls}", __dfOps);')
        body.append("            long __dfT = System.nanoTime();")
        body.append("            List<Object> __dfOuts = OpsRunner.execute(__dfPlan);")
        body.append("            double __dfMs = (System.nanoTime() - __dfT) / 1e6;")
        body.append(_emit(i, "__dfOuts", "__dfMs", spec))

    elif kind == "design":
        cls = spec["design_class"]
        body.append("            List<Object> __dfOuts = new ArrayList<>();")
        body.append("            Object __dfObj = null;")
        body.append("            long __dfT = System.nanoTime();")
        for op, args in zip(test["ops"], test["args"]):
            argl = "new Object[]{" + ", ".join(boxed(a) for a in args) + "}"
            if op == cls:
                body.append(f"            __dfObj = OpsRunner.construct({cls}.class, {argl});")
                body.append("            __dfOuts.add(null);")
            else:
                body.append(f'            __dfOuts.add(OpsRunner.call(__dfObj, "{op}", {argl}));')
        body.append("            double __dfMs = (System.nanoTime() - __dfT) / 1e6;")
        body.append(_emit(i, "__dfOuts", "__dfMs", spec))

    elif kind == "roundtrip":
        decls, order = _args_block(spec, test, spills=spills, tid=i)
        cls = spec.get("design_class", "Solution")
        fresh = spec.get("fresh_instances")
        body.append(decls)
        if not fresh:
            body.append(f"            {cls} __dfSol = new {cls}();")
        body.append("            long __dfT = System.nanoTime();")
        prev = order[0]
        for step, method in enumerate(spec["chain"]):
            # LeetCode runs each step on a separate instance, so state kept in a
            # field between serialize and deserialize cannot carry the answer.
            target = f"new {cls}()" if fresh else "__dfSol"
            body.append(f"            var __dfV{step} = {target}.{method}({prev});")
            prev = f"__dfV{step}"
        body.append("            double __dfMs = (System.nanoTime() - __dfT) / 1e6;")
        if spec.get("alias_probe") == "tree":
            body.append(f"            TreeNode.poison({order[0]});")
        body.append(_emit(i, prev, "__dfMs", spec))

    else:
        decls, order = _args_block(spec, test, spills=spills, tid=i)
        call = ", ".join(order)
        body.append(decls)
        body.append("            Solution __dfSol = new Solution();")
        body.append("            long __dfT = System.nanoTime();")
        if kind == "inplace":
            body.append(f"            __dfSol.{entry}({call});")
            target = order[spec.get("inplace_arg", 0)]
            body.append("            double __dfMs = (System.nanoTime() - __dfT) / 1e6;")
            body.append(_emit(i, target, "__dfMs", spec))
        else:
            body.append(f"            var __dfR = __dfSol.{entry}({call});")
            probe = spec.get("alias_probe")
            target = order[spec.get('alias_probe_arg', 0)] if probe else None
            if probe == "random_list" and spec.get("node_class") == "random":
                body.append(f"            __poisonRandom({target});")
            elif probe == "graph" and spec.get("node_class") == "graph":
                body.append(f"            __poisonGraph({target});")
            elif probe:
                cls = {"graph": "GraphNode", "random_list": "RandomNode"}[probe]
                body.append(f"            {cls}.poison({target});")
            body.append("            double __dfMs = (System.nanoTime() - __dfT) / 1e6;")
            if spec.get("ret") == "random_list" and spec.get("node_class") == "random":
                result = "__serRandom(__dfR)"
            elif spec.get("ret") == "graph" and spec.get("node_class") == "graph":
                result = "__serGraph(__dfR)"
            elif spec.get("ret") == "tree_val":
                # A node returned from inside the input tree (e.g. an LCA) is
                # reported by value, as LeetCode prints it — not as a subtree.
                result = "(__dfR == null ? null : (Object) __dfR.val)"
            else:
                result = "__dfR"
            body.append(_emit(i, result, "__dfMs", spec))

    body += [
        "        } catch (Throwable e) {",
        f"            fail({i}, e);",
        "        }",
        "    }",
    ]
    return "\n".join(body)


NODE_RETS = {"linked", "tree", "graph", "random_list"}


def _emit(i, value, ms, spec=None):
    # An empty list/tree is [] in LeetCode's notation, never null.
    writer = "Json.writeNode" if (spec or {}).get("ret") in NODE_RETS else "Json.write"
    return (f'            System.out.println("{{\\"i\\":{i},\\"ok\\":true,\\"ms\\":" '
            f'+ {ms} + ",\\"v\\":" + {writer}({value}) + "}}");\n'
            "            System.out.flush();")


# LeetCode names the random-pointer node `Node` (val, next, random). The harness
# jar cannot ship a class by that name (Clone Graph's node is also `Node`), so for
# problems declaring node_class "random" the judge writes LeetCode's exact
# definition beside the solution, and Main.java builds/serialises/poisons it via
# the helpers below. A pasted LeetCode solution then compiles unchanged.
RANDOM_NODE_JAVA = """class Node {
    int val;
    Node next;
    Node random;

    public Node(int val) {
        this.val = val;
        this.next = null;
        this.random = null;
    }
}
"""

RANDOM_NODE_HELPERS = """
    static Node __buildRandom(int[][] pairs) {
        if (pairs.length == 0) return null;
        Node[] ns = new Node[pairs.length];
        for (int i = 0; i < pairs.length; i++) ns[i] = new Node(pairs[i][0]);
        for (int i = 0; i < pairs.length; i++) {
            if (i + 1 < pairs.length) ns[i].next = ns[i + 1];
            ns[i].random = pairs[i][1] < 0 ? null : ns[pairs[i][1]];
        }
        return ns[0];
    }

    /** [[val, randomIndex-or-null], ...]. A random pointer that leaves the returned
     *  list (e.g. back into the original) serialises as null and fails the compare. */
    static List<Object> __serRandom(Node head) {
        Map<Node, Integer> idx = new IdentityHashMap<>();
        int i = 0;
        for (Node c = head; c != null && i <= 100000; c = c.next) idx.put(c, i++);
        List<Object> out = new ArrayList<>();
        int guard = 0;
        for (Node c = head; c != null && guard++ <= 100000; c = c.next)
            out.add(Arrays.asList(c.val, c.random == null ? null : idx.get(c.random)));
        return out;
    }

    static void __poisonRandom(Node head) {
        Set<Node> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        for (Node c = head; c != null && seen.add(c); c = c.next) c.val = -c.val;
    }
"""


# Clone Graph's node, exactly as LeetCode defines it (same reason as above).
GRAPH_NODE_JAVA = """import java.util.*;

class Node {
    public int val;
    public List<Node> neighbors;
    public Node() {
        val = 0;
        neighbors = new ArrayList<Node>();
    }
    public Node(int _val) {
        val = _val;
        neighbors = new ArrayList<Node>();
    }
    public Node(int _val, ArrayList<Node> _neighbors) {
        val = _val;
        neighbors = _neighbors;
    }
}
"""

GRAPH_NODE_HELPERS = """
    /** adj[i] holds the 1-based neighbours of node i+1. */
    static Node __buildGraph(int[][] adj) {
        if (adj.length == 0) return null;
        Node[] ns = new Node[adj.length + 1];
        for (int i = 1; i <= adj.length; i++) ns[i] = new Node(i);
        for (int i = 1; i <= adj.length; i++)
            for (int nb : adj[i - 1]) ns[i].neighbors.add(ns[nb]);
        return ns[1];
    }

    /** Adjacency list ordered by val, mirroring harness.ser_graph. */
    static List<List<Integer>> __serGraph(Node start) {
        if (start == null) return null;
        Map<Integer, List<Integer>> adj = new TreeMap<>();
        Set<Node> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        Deque<Node> q = new ArrayDeque<>();
        q.add(start);
        seen.add(start);
        while (!q.isEmpty()) {
            Node c = q.poll();
            List<Integer> nb = new ArrayList<>();
            for (Node x : c.neighbors) {
                nb.add(x.val);
                if (seen.add(x)) q.add(x);
            }
            Collections.sort(nb);
            adj.put(c.val, nb);
        }
        return new ArrayList<>(adj.values());
    }

    /** Negates every original node, so a "clone" that kept any of them serialises wrong. */
    static void __poisonGraph(Node start) {
        if (start == null) return;
        Set<Node> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        Deque<Node> q = new ArrayDeque<>();
        q.add(start);
        seen.add(start);
        while (!q.isEmpty()) {
            Node c = q.poll();
            c.val = -c.val;
            for (Node nb : c.neighbors) if (seen.add(nb)) q.add(nb);
        }
    }
"""

NODE_CLASSES = {
    "random": ("Node.java", RANDOM_NODE_JAVA, RANDOM_NODE_HELPERS),
    "graph": ("Node.java", GRAPH_NODE_JAVA, GRAPH_NODE_HELPERS),
}


def extra_sources(spec):
    """Generated source files to compile alongside Solution.java and Main.java."""
    nc = NODE_CLASSES.get(spec.get("node_class"))
    return {nc[0]: nc[1]} if nc else {}


def generate_main(spec, tests, spills=None):
    """spills, when given, is filled with {filename: contents} to write beside Main.java."""
    methods = [_test_method(spec, t, i, spills) for i, t in enumerate(tests)]
    calls = "\n".join(f"        t{i}();" for i in range(len(tests)))
    return f"""import java.util.*;

public class Main {{
    public static void main(String[] argv) {{
{calls}
    }}

    static void fail(int i, Throwable e) {{
        Throwable c = e;
        while (c.getCause() != null && c instanceof java.lang.reflect.InvocationTargetException) c = c.getCause();
        StringBuilder tr = new StringBuilder();
        StackTraceElement[] st = c.getStackTrace();
        for (int k = 0; k < Math.min(3, st.length); k++) tr.append(st[k]).append(" | ");
        System.out.println("{{\\"i\\":" + i + ",\\"ok\\":false,\\"err\\":"
            + Json.write(c.getClass().getSimpleName() + ": " + c.getMessage())
            + ",\\"trace\\":" + Json.write(tr.toString()) + "}}");
        System.out.flush();
    }}

{NODE_CLASSES[spec["node_class"]][2] if spec.get("node_class") in NODE_CLASSES else ""}
{chr(10).join(methods)}
}}
"""
