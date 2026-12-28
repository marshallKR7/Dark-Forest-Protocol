#!/usr/bin/env python3
"""Chapter 10 — ROSETTA CORPUS, all 3 missions (Tries).

Every expected output comes from a trie that is first cross-checked against an
independent brute force (a set of words plus a set of every prefix; a linear
scan with per-character pattern matching; one Word Search per word) on random
small inputs.
"""
import itertools
import random
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(10)
LOWER = string.ascii_lowercase


# ----------------------------------------------------------- simulators

def trie_sim(ops, args):
    root, out = {}, []
    for op, a in zip(ops, args):
        if op == "insert":
            node = root
            for ch in a[0]:
                node = node.setdefault(ch, {})
            node["$"] = True
            out.append(None)
        elif op in ("search", "startsWith"):
            node = root
            for ch in a[0]:
                node = node.get(ch)
                if node is None:
                    break
            out.append(node is not None and (op == "startsWith" or "$" in node))
        else:
            out.append(None)
    return out


def trie_brute(ops, args):
    words, prefixes, out = set(), set(), []
    for op, a in zip(ops, args):
        if op == "insert":
            words.add(a[0])
            prefixes.update(a[0][:k] for k in range(len(a[0]) + 1))
            out.append(None)
        elif op == "search":
            out.append(a[0] in words)
        elif op == "startsWith":
            out.append(a[0] in prefixes)
        else:
            out.append(None)
    return out


def wild_sim(ops, args):
    root, out = {}, []

    def match(word, i, node):
        if i == len(word):
            return "$" in node
        if word[i] == ".":
            return any(match(word, i + 1, ch) for k, ch in node.items() if k != "$")
        nxt = node.get(word[i])
        return nxt is not None and match(word, i + 1, nxt)

    for op, a in zip(ops, args):
        if op == "addWord":
            node = root
            for ch in a[0]:
                node = node.setdefault(ch, {})
            node["$"] = True
            out.append(None)
        elif op == "search":
            out.append(match(a[0], 0, root))
        else:
            out.append(None)
    return out


def wild_brute(ops, args):
    words, out = [], []
    for op, a in zip(ops, args):
        if op == "addWord":
            words.append(a[0])
            out.append(None)
        elif op == "search":
            q = a[0]
            out.append(any(len(w) == len(q) and all(p in (".", c) for p, c in zip(q, w))
                           for w in words))
        else:
            out.append(None)
    return out


def find_words(board, words):
    """Trie DFS that removes each word once found and prunes dead branches."""
    root = {}
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node["$"] = w
    b = [row[:] for row in board]
    R, C, out = len(b), len(b[0]), []

    def dfs(r, c, parent):
        ch = b[r][c]
        node = parent[ch]
        w = node.pop("$", None)
        if w is not None:
            out.append(w)
        b[r][c] = "#"
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < R and 0 <= nc < C and b[nr][nc] in node:
                dfs(nr, nc, node)
        b[r][c] = ch
        if not node:
            parent.pop(ch)

    for r in range(R):
        for c in range(C):
            if b[r][c] in root:
                dfs(r, c, root)
    return out


def exist(board, word):
    """Explicit stack of whole paths, one word at a time."""
    R, C = len(board), len(board[0])
    stack = [((r, c),) for r in range(R) for c in range(C) if board[r][c] == word[0]]
    while stack:
        path = stack.pop()
        if len(path) == len(word):
            return True
        r, c = path[-1]
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (0 <= nr < R and 0 <= nc < C and (nr, nc) not in path
                    and board[nr][nc] == word[len(path)]):
                stack.append(path + ((nr, nc),))
    return False


def find_words_brute(board, words):
    return [w for w in words if exist(board, w)]


# ----------------------------------------------------------- generators

def rword(alpha, lo, hi):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def trie_case_ops(n, alpha, lo, hi, p_insert=0.4):
    ops, args, words = ["Trie"], [[]], []
    for _ in range(n):
        r = rng.random()
        if r < p_insert or not words:
            w = rword(alpha, lo, hi)
            words.append(w)
            ops.append("insert")
            args.append([w])
            continue
        op = "search" if rng.random() < 0.5 else "startsWith"
        k = rng.random()
        if k < 0.35:                                  # a word that was inserted
            q = rng.choice(words)
        elif k < 0.7:                                 # a prefix (or extension) of one
            w = rng.choice(words)
            q = w[:rng.randint(1, len(w))] if rng.random() < 0.7 else w + rng.choice(alpha)
        else:
            q = rword(alpha, lo, hi)
        ops.append(op)
        args.append([q])
    return ops, args


def wild_case_ops(n, alpha, lo, hi, p_add=0.45):
    ops, args, words = ["WordDictionary"], [[]], []
    for _ in range(n):
        if rng.random() < p_add or not words:
            w = rword(alpha, lo, hi)
            words.append(w)
            ops.append("addWord")
            args.append([w])
            continue
        q = list(rng.choice(words) if rng.random() < 0.6 else rword(alpha, lo, hi))
        if rng.random() < 0.15 and len(q) < 25:
            q.append(rng.choice(alpha))               # one letter too long
        for i in rng.sample(range(len(q)), min(len(q), rng.randint(0, 2))):
            q[i] = "."
        ops.append("search")
        args.append(["".join(q)])
    return ops, args


# ----------------------------------------------------------- cross-checks

for _ in range(300):
    o, a = trie_case_ops(rng.randint(1, 40), "abc", 1, 5)
    assert trie_sim(o, a) == trie_brute(o, a)
    o, a = wild_case_ops(rng.randint(1, 40), "abc", 1, 5)
    assert wild_sim(o, a) == wild_brute(o, a), (o, a)
for _ in range(300):
    R, C = rng.randint(1, 4), rng.randint(1, 4)
    b = [[rng.choice("abc") for _ in range(C)] for _ in range(R)]
    ws = list({rword("abc", 1, 6) for _ in range(rng.randint(1, 25))})
    assert sorted(find_words(b, ws)) == sorted(find_words_brute(b, ws)), (b, ws)


# ----------------------------------------------------------- test builders

def design(ops, args, sim, vis=False):
    return {"ops": ops, "args": args, "out": sim(ops, args), **({"visible": True} if vis else {})}


def t(args, out, vis=False):
    return {"in": args, "out": out, **({"visible": True} if vis else {})}


def unique_words(n, alpha, lo, hi):
    # A dict, not a set: set order follows string hashes, which Python
    # randomises per process, and the tests must come out identical every run.
    seen = {}
    while len(seen) < n:
        seen.setdefault(rword(alpha, lo, hi), None)
    return list(seen)


# stress inputs, fixed by the seed
TRIE_EX = (["Trie", "insert", "search", "search", "startsWith", "insert", "search"],
           [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]])
_tw = [rword("abcdefgh", 8, 12) for _ in range(10000)]
TRIE_SCAN = (["Trie"] + ["insert"] * 10000 + ["startsWith" if i % 4 else "search" for i in range(19999)],
             [[]] + [[w] for w in _tw]
             + [[rword("abcdefgh", 5, 8) if i % 3 else rng.choice(_tw)[:rng.randint(1, 12)]]
                for i in range(19999)])
TRIE_MIX = trie_case_ops(29999, LOWER, 1, 12)
TRIE_LONG = (["Trie"] + ["insert"] * 40 + ["search", "startsWith"] * 40,
             [[]] + [[rword("ab", 1500, 2000)] for _ in range(40)]
             + [[rword("ab", 1500, 2000)] for _ in range(80)])
TRIE_LONG[1][41:] = [[TRIE_LONG[1][1 + i // 2][0][: (2000 if i % 4 == 0 else 1999)]]
                     for i in range(80)]

WILD_EX = (["WordDictionary", "addWord", "addWord", "addWord", "search", "search", "search", "search"],
           [[], ["bad"], ["dad"], ["mad"], ["pad"], ["bad"], [".ad"], ["b.."]])
WILD_BIG = wild_case_ops(9999, "abc", 1, 25)
WILD_MIX = wild_case_ops(9999, LOWER[:6], 2, 8)

WS_EX = [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]]
A12 = [["a"] * 12 for _ in range(12)]
# 'a' everywhere but the bottom row, so every word's letters ARE on the board and a
# letter-count filter cannot skip any of them; each word then shares a six-'a' prefix.
BOTTOM = [["a"] * 12 for _ in range(11)] + [list("bcdefghijklm")]
BOTTOM_WORDS = ["a" * 6 + "".join(p) for p in itertools.product("bcdefghijklm", repeat=4)]
rng.shuffle(BOTTOM_WORDS)
R12 = lambda alpha: [[rng.choice(alpha) for _ in range(12)] for _ in range(12)]  # noqa: E731
WS_AB = (R12("ab"), unique_words(2046, "ab", 1, 10))
WS_ABCD = (R12("abcd"), unique_words(30000, "abcd", 1, 10))
WS_AZ = (R12(LOWER), unique_words(30000, LOWER, 1, 10))

assert len(TRIE_SCAN[0]) - 1 <= 30000 and len(TRIE_MIX[0]) - 1 <= 30000
assert len(WILD_BIG[0]) - 1 <= 10000 and len(WILD_MIX[0]) - 1 <= 10000
assert all(q.count(".") <= 2 for o, a in (WILD_BIG, WILD_MIX) for op, (q,) in zip(o[1:], a[1:])
           if op == "search")
assert all(len(q) <= 25 for o, a in (WILD_BIG, WILD_MIX) for (q,) in a[1:])
assert len(BOTTOM_WORDS) <= 30000 and len(set(BOTTOM_WORDS)) == len(BOTTOM_WORDS)


MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "implement-trie-prefix-tree",
 "story": {
   "title": "The Prefix Index",
   "brief": "<p>The lexicon is still arriving — one unbroken stream of glyphs, no spaces, "
            "no punctuation. The linguists already recognise thousands of words in it. "
            "What they cannot do is <em>segment</em> it: reading glyph by glyph, they need "
            "to know at every step whether the glyphs so far are a known word, and whether "
            "any known word could still be forming.</p>"
            "<p>A sorted list answers the first question slowly and the second one worse. "
            "Build an index where every word shares storage with every other word that "
            "starts the same way, so a question about a prefix costs the length of the "
            "prefix — not the size of the lexicon.</p>",
   "directive": "Implement a trie with insert, search and startsWith.",
   "reward": "The index holds. The segmenter reads the stream one glyph at a time and "
             "always knows whether a word could still be forming. The first sentence it "
             "cuts out has eleven words, and four of them mean 'sun'."
 },
 "spec": {
   "statement": "<p>A <strong>trie</strong> (pronounced \"try\"), or prefix tree, is a tree "
                "data structure used to efficiently store and retrieve keys in a set of "
                "strings. Implement the <code>Trie</code> class:</p>"
                "<ul>"
                "<li><code>Trie()</code> initialises the trie object.</li>"
                "<li><code>void insert(String word)</code> inserts <code>word</code>.</li>"
                "<li><code>boolean search(String word)</code> returns <code>true</code> if "
                "<code>word</code> was inserted before, <code>false</code> otherwise.</li>"
                "<li><code>boolean startsWith(String prefix)</code> returns "
                "<code>true</code> if some previously inserted word has the prefix "
                "<code>prefix</code>, <code>false</code> otherwise.</li>"
                "</ul>",
   "examples": [
     {"input": '["Trie","insert","search","search","startsWith","insert","search"]\n'
               '[[],["apple"],["apple"],["app"],["app"],["app"],["app"]]',
      "output": "[null,null,true,false,true,null,true]",
      "explain": "\"app\" is only a prefix until it is inserted as a word of its own."},
   ],
   "constraints": ["1 <= word.length, prefix.length <= 2000",
                   "word and prefix consist only of lowercase English letters",
                   "at most 3 * 10^4 calls in total to insert, search and startsWith"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Trie {\n\n    public Trie() {\n        \n    }\n\n    public void insert(String word) {\n        \n    }\n\n    public boolean search(String word) {\n        \n    }\n\n    public boolean startsWith(String prefix) {\n        \n    }\n}",
   "python": "class Trie:\n\n    def __init__(self):\n        pass\n\n    def insert(self, word: str) -> None:\n        pass\n\n    def search(self, word: str) -> bool:\n        pass\n\n    def startsWith(self, prefix: str) -> bool:\n        pass",
 },
 "judge": {"kind": "design", "design_class": "Trie", "void_ops": ["insert"], "compare": "exact",
           "timeout": {"java": 10, "python": 10}, "time_limit_ms": {"java": 60, "python": 800}},
 "tests": [
   design(*TRIE_EX, trie_sim, True),
   design(["Trie", "search", "startsWith", "insert", "search", "startsWith", "search"],
          [[], ["a"], ["a"], ["a"], ["a"], ["a"], ["aa"]], trie_sim),
   design(["Trie", "insert", "insert", "search", "search", "search", "startsWith", "startsWith"],
          [[], ["apple"], ["apply"], ["appl"], ["apply"], ["applesauce"], ["appl"], ["apples"]],
          trie_sim),
   design(["Trie", "insert", "insert", "search", "startsWith", "search"],
          [[], ["ab"], ["ab"], ["ab"], ["abc"], ["b"]], trie_sim),
   design(*trie_case_ops(60, "ab", 1, 6), trie_sim),
   design(*trie_case_ops(200, "abc", 1, 8), trie_sim),
   design(*TRIE_LONG, trie_sim),
   design(*TRIE_MIX, trie_sim),
   design(*TRIE_SCAN, trie_sim),
 ],
 "hints": [
   "Many words share beginnings. Store each shared beginning once: a tree where every "
   "edge is a letter, so the path from the root spells a prefix.",
   "Each node holds up to 26 children (an array indexed by c − 'a', or a map). Inserting "
   "walks down, creating missing children. Both queries are the same walk — so what tells "
   "search and startsWith apart?",
   "Mark the node where an inserted word ends (an end-of-word flag). search walks the word "
   "and checks the flag; startsWith only needs the walk to succeed. Every operation is "
   "O(L) for a string of length L, however many words are stored — scanning a list of "
   "words for a prefix is O(N · L) per call.",
 ],
 "complexity": {"time": "O(L) per operation", "space": "O(total characters inserted)"},
 "viz": "trie",
 "viz_input": {"mode": "trie",
               "ops": ["Trie", "insert", "insert", "insert", "search", "startsWith", "search",
                       "search", "insert", "search"],
               "args": [[], ["apple"], ["apply"], ["ape"], ["app"], ["app"], ["apple"], ["bat"],
                        ["app"], ["app"]]},
 "reference": {
   "java": """class Trie {
    private static final class Node {
        final Node[] next = new Node[26];
        boolean end;
    }

    private final Node root = new Node();

    public Trie() {
    }

    public void insert(String word) {
        Node cur = root;
        for (int i = 0; i < word.length(); i++) {
            int c = word.charAt(i) - 'a';
            if (cur.next[c] == null) cur.next[c] = new Node();
            cur = cur.next[c];
        }
        cur.end = true;
    }

    public boolean search(String word) {
        Node n = walk(word);
        return n != null && n.end;
    }

    public boolean startsWith(String prefix) {
        return walk(prefix) != null;
    }

    private Node walk(String s) {
        Node cur = root;
        for (int i = 0; i < s.length() && cur != null; i++) cur = cur.next[s.charAt(i) - 'a'];
        return cur;
    }
}""",
   "python": """class Trie:

    def __init__(self):
        self.root = {}

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def search(self, word):
        node = self._walk(word)
        return node is not None and "$" in node

    def startsWith(self, prefix):
        return self._walk(prefix) is not None

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.get(ch)
            if node is None:
                return None
        return node""",
 },
 "wrong": {
   "note": "search only checks that the path exists, never the end-of-word flag, so a "
           "prefix like \"app\" counts as a word after inserting \"apple\".",
   "java": """class Trie {
    private static final class Node {
        final Node[] next = new Node[26];
    }

    private final Node root = new Node();

    public Trie() {
    }

    public void insert(String word) {
        Node cur = root;
        for (int i = 0; i < word.length(); i++) {
            int c = word.charAt(i) - 'a';
            if (cur.next[c] == null) cur.next[c] = new Node();
            cur = cur.next[c];
        }
    }

    public boolean search(String word) {
        return walk(word) != null;
    }

    public boolean startsWith(String prefix) {
        return walk(prefix) != null;
    }

    private Node walk(String s) {
        Node cur = root;
        for (int i = 0; i < s.length() && cur != null; i++) cur = cur.next[s.charAt(i) - 'a'];
        return cur;
    }
}""",
 },
 "slow": {
   "note": "Correct, but answers startsWith by scanning every stored word — O(N · L) per "
           "query instead of O(L).",
   "java": """import java.util.*;

class Trie {
    private final Set<String> words = new HashSet<>();
    private final List<String> all = new ArrayList<>();

    public Trie() {
    }

    public void insert(String word) {
        if (words.add(word)) all.add(word);
    }

    public boolean search(String word) {
        return words.contains(word);
    }

    public boolean startsWith(String prefix) {
        for (String w : all) if (w.startsWith(prefix)) return true;
        return false;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "design-add-and-search-words-data-structure",
 "story": {
   "title": "Damaged Glyphs",
   "brief": "<p>Not every glyph survived the trip. Across forty light-years of dust, parts "
            "of the stream arrived unreadable, and the decoder marks each lost glyph with a "
            "dot.</p>"
            "<p>The linguists keep adding words to their dictionary as they confirm them. "
            "For every damaged word they need to know whether <em>any</em> confirmed word "
            "fits it — same length, every readable glyph in place, a dot matching anything. "
            "At most two glyphs in a word are ever lost.</p>",
   "directive": "Support addWord and search, where '.' in a search matches any one letter.",
   "reward": "Most damaged words have exactly one fit. The few that fit several are all "
             "words for the same thing: a day when the suns do not rise."
 },
 "spec": {
   "statement": "<p>Design a data structure that supports adding new words and finding "
                "whether a string matches any previously added string. Implement the "
                "<code>WordDictionary</code> class:</p>"
                "<ul>"
                "<li><code>WordDictionary()</code> initialises the object.</li>"
                "<li><code>void addWord(String word)</code> adds <code>word</code> to the "
                "data structure; it can be matched later.</li>"
                "<li><code>boolean search(String word)</code> returns <code>true</code> if "
                "any string in the data structure matches <code>word</code>, "
                "<code>false</code> otherwise. <code>word</code> may contain dots "
                "<code>'.'</code>, and a dot can be matched with any letter.</li>"
                "</ul>",
   "examples": [
     {"input": '["WordDictionary","addWord","addWord","addWord","search","search","search","search"]\n'
               '[[],["bad"],["dad"],["mad"],["pad"],["bad"],[".ad"],["b.."]]',
      "output": "[null,null,null,null,false,true,true,true]", "explain": None},
   ],
   "constraints": ["1 <= word.length <= 25",
                   "word in addWord consists of lowercase English letters",
                   "word in search consists of '.' or lowercase English letters",
                   "there are at most 2 dots in word for search queries",
                   "at most 10^4 calls in total to addWord and search"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass WordDictionary {\n\n    public WordDictionary() {\n        \n    }\n\n    public void addWord(String word) {\n        \n    }\n\n    public boolean search(String word) {\n        \n    }\n}",
   "python": "class WordDictionary:\n\n    def __init__(self):\n        pass\n\n    def addWord(self, word: str) -> None:\n        pass\n\n    def search(self, word: str) -> bool:\n        pass",
 },
 "judge": {"kind": "design", "design_class": "WordDictionary", "void_ops": ["addWord"],
           "compare": "exact", "timeout": {"java": 10, "python": 10}},
 "tests": [
   design(*WILD_EX, wild_sim, True),
   design(["WordDictionary", "search", "addWord", "search", "search", "search", "search"],
          [[], ["a"], ["a"], ["."], [".."], ["a."], ["a"]], wild_sim),
   design(["WordDictionary", "addWord", "addWord", "search", "search", "search", "search"],
          [[], ["bad"], ["bze"], ["b.e"], ["b.d"], ["..e"], ["b.."]], wild_sim),
   design(["WordDictionary", "addWord", "addWord", "search", "search", "search", "search", "search"],
          [[], ["at"], ["and"], ["a"], [".at"], ["an."], ["a.d."], ["..."]], wild_sim),
   design(["WordDictionary", "addWord", "addWord", "addWord", "search", "search", "search"],
          [[], ["ab"], ["abc"], ["abcd"], ["ab."], ["ab.."], ["ab..."]], wild_sim),
   design(*wild_case_ops(80, "ab", 1, 5), wild_sim),
   design(*wild_case_ops(400, "abc", 1, 7), wild_sim),
   design(*WILD_MIX, wild_sim),
   design(*WILD_BIG, wild_sim),
 ],
 "hints": [
   "Without dots this is exactly a trie search. A dot is the only new thing: at that "
   "position, which children could the word continue into?",
   "Any of them. So search becomes a DFS: a letter follows one edge, a dot tries every "
   "existing child and succeeds if <em>any</em> branch succeeds.",
   "match(i, node): at the end return node.end; for a letter follow that child (fail if "
   "missing); for '.', loop over the non-null children and return true as soon as one "
   "branch matches — returning the first child's result instead is a classic bug. With at "
   "most two dots the search touches at most 26² paths.",
 ],
 "complexity": {"time": "O(L) per addWord; O(26^d · L) per search with d dots",
                "space": "O(total characters added)"},
 "viz": "trie", "viz_input": {"mode": "wild", "words": ["bad", "dad", "mad", "bze"],
                              "queries": ["pad", "bad", ".ad", "b.e", "b.."]},
 "reference": {
   "java": """class WordDictionary {
    private static final class Node {
        final Node[] next = new Node[26];
        boolean end;
    }

    private final Node root = new Node();

    public WordDictionary() {
    }

    public void addWord(String word) {
        Node cur = root;
        for (int i = 0; i < word.length(); i++) {
            int c = word.charAt(i) - 'a';
            if (cur.next[c] == null) cur.next[c] = new Node();
            cur = cur.next[c];
        }
        cur.end = true;
    }

    public boolean search(String word) {
        return match(word, 0, root);
    }

    private boolean match(String w, int i, Node node) {
        if (i == w.length()) return node.end;
        char ch = w.charAt(i);
        if (ch == '.') {
            for (Node child : node.next)
                if (child != null && match(w, i + 1, child)) return true;
            return false;
        }
        Node child = node.next[ch - 'a'];
        return child != null && match(w, i + 1, child);
    }
}""",
   "python": """class WordDictionary:

    def __init__(self):
        self.root = {}

    def addWord(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def search(self, word):
        def match(i, node):
            if i == len(word):
                return "$" in node
            ch = word[i]
            if ch == ".":
                return any(match(i + 1, child) for key, child in node.items() if key != "$")
            child = node.get(ch)
            return child is not None and match(i + 1, child)

        return match(0, self.root)""",
 },
 "wrong": {
   "note": "At a dot, returns whatever the first existing child returns instead of trying "
           "the others — \"b.e\" misses \"bze\" when \"bad\" was added first.",
   "java": """class WordDictionary {
    private static final class Node {
        final Node[] next = new Node[26];
        boolean end;
    }

    private final Node root = new Node();

    public WordDictionary() {
    }

    public void addWord(String word) {
        Node cur = root;
        for (int i = 0; i < word.length(); i++) {
            int c = word.charAt(i) - 'a';
            if (cur.next[c] == null) cur.next[c] = new Node();
            cur = cur.next[c];
        }
        cur.end = true;
    }

    public boolean search(String word) {
        return match(word, 0, root);
    }

    private boolean match(String w, int i, Node node) {
        if (i == w.length()) return node.end;
        char ch = w.charAt(i);
        if (ch == '.') {
            for (Node child : node.next)
                if (child != null) return match(w, i + 1, child);
            return false;
        }
        Node child = node.next[ch - 'a'];
        return child != null && match(w, i + 1, child);
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "word-search-ii",
 "limits": {"board.length": [1, 12], "words.length": [1, 30000]},
 "story": {
   "title": "The Whole Inscription",
   "brief": "<p>Back to the hull. With the lexicon indexed, the lattice of glyphs on the "
            "seed bank is no longer a puzzle with one word in it — it is covered in words, "
            "running in every direction, sharing glyphs where they cross.</p>"
            "<p>The linguists hand you the full word list and ask for every word on it "
            "that can be traced on the hull: adjacent glyphs, horizontally or vertically, "
            "no glyph twice in one word. Tracing each word separately would take longer "
            "than the probe has left. The words share prefixes; so should the search.</p>",
   "directive": "Return every word from the list that can be traced on the board.",
   "reward": "The inscription comes apart into words, and the words line up into rows — "
             "not sentences. Coordinates. The hull is a chart."
 },
 "spec": {
   "statement": "<p>Given an <code>m x n</code> <code>board</code> of characters and a list "
                "of strings <code>words</code>, return all words on the board, in any "
                "order.</p>"
                "<p>Each word must be constructed from letters of sequentially adjacent "
                "cells, where adjacent cells are horizontally or vertically neighbouring. "
                "The same letter cell may not be used more than once in a word. Each word "
                "appears in the answer at most once.</p>",
   "examples": [
     {"input": 'board = [["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]], '
               'words = ["oath","pea","eat","rain"]',
      "output": '["eat","oath"]', "explain": None},
     {"input": 'board = [["a","b"],["c","d"]], words = ["abcb"]', "output": "[]",
      "explain": None},
   ],
   "constraints": ["m == board.length", "n == board[i].length", "1 <= m, n <= 12",
                   "board[i][j] is a lowercase English letter", "1 <= words.length <= 3 * 10^4",
                   "1 <= words[i].length <= 10", "words[i] consists of lowercase English letters",
                   "all the strings of words are unique"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public List<String> findWords(char[][] board, String[] words) {\n        \n    }\n}",
   "python": "class Solution:\n    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:\n        pass",
 },
 "judge": {"kind": "function", "entry": "findWords", "args": ["board", "words"],
           "arg_types": {"board": "char[][]", "words": "string[]"}, "compare": "unordered",
           "timeout": {"java": 12, "python": 30}, "time_limit_ms": {"java": 800, "python": 5000}},
 "tests": [t({"board": b, "words": w}, find_words(b, w), vis) for b, w, vis in [
     (WS_EX, ["oath", "pea", "eat", "rain"], True),
     ([["a", "b"], ["c", "d"]], ["abcb"], True),
     ([["a"]], ["a"], False), ([["a"]], ["b"], False), ([["a", "a"]], ["a"], False),
     ([["a", "a"]], ["aaa"], False), ([["a", "a"]], ["aa", "a", "aaa"], False),
     ([["a", "b"], ["c", "d"]], ["ab", "cb", "ad", "bd", "ac", "ca", "da", "bc", "db", "adcb",
                                 "dabc", "abb", "acb", "abdc"], False),
     ([["a", "b", "c"], ["x", "y", "z"]], ["a", "ab", "abc", "abcz", "abcy", "b", "zyx",
                                           "cba", "axyzcb", "abczyx", "abczyxa"], False),
     ([["o", "a", "b", "n"], ["o", "t", "a", "e"], ["a", "h", "k", "r"], ["a", "f", "l", "v"]],
      ["oa", "oaa"], False),
     (WS_EX, ["oath", "oat", "oaths", "eat", "eath", "tea", "hat", "rake", "klf", "naan",
              "aaa", "ate", "nae", "ihi"], False),
     (A12, ["a" * k for k in range(1, 11)], False),
     (A12, ["a" * 9 + c for c in LOWER[1:]], False),
     (*WS_AB, False), (*WS_ABCD, False), (*WS_AZ, False),
     (BOTTOM, BOTTOM_WORDS, False),
 ]],
 "hints": [
   "You already know how to search the board for one word. Running that once per word "
   "repeats the same work: thousands of words share their first few letters, and each "
   "search re-walks those letters from every cell.",
   "Put every word into a trie and walk the board <em>and</em> the trie together: from a "
   "cell, step to a neighbour only if the trie has a child for its letter. One DFS now "
   "serves every word sharing that prefix at once.",
   "Store the full word at its end node. In the DFS, when a node holds a word, add it and "
   "clear it — so a word traced twice is reported once. Mark the cell ('#') before "
   "recursing and restore it after. Optional but fast: when a node has no children and no "
   "word left, unlink it from its parent so later searches stop there. Worst case "
   "O(m · n · 4 · 3^(L−1)).",
 ],
 "complexity": {"time": "O(m · n · 3^L) plus O(total word length) to build the trie",
                "space": "O(total word length)"},
 "viz": "trie", "viz_input": {"mode": "board", "board": WS_EX, "words": ["oath", "pea", "eat", "rain"]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    private static final class Node {
        final Node[] next = new Node[26];
        int kids;
        String word;
    }

    public List<String> findWords(char[][] board, String[] words) {
        Node root = new Node();
        for (String w : words) {
            Node cur = root;
            for (int i = 0; i < w.length(); i++) {
                int c = w.charAt(i) - 'a';
                if (cur.next[c] == null) {
                    cur.next[c] = new Node();
                    cur.kids++;
                }
                cur = cur.next[c];
            }
            cur.word = w;
        }
        List<String> found = new ArrayList<>();
        for (int r = 0; r < board.length; r++)
            for (int c = 0; c < board[0].length; c++)
                dfs(board, r, c, root, found);
        return found;
    }

    private void dfs(char[][] b, int r, int c, Node parent, List<String> found) {
        if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] == '#') return;
        char ch = b[r][c];
        Node node = parent.next[ch - 'a'];
        if (node == null) return;
        if (node.word != null) {
            found.add(node.word);
            node.word = null;
        }
        b[r][c] = '#';
        dfs(b, r + 1, c, node, found);
        dfs(b, r - 1, c, node, found);
        dfs(b, r, c + 1, node, found);
        dfs(b, r, c - 1, node, found);
        b[r][c] = ch;
        if (node.kids == 0 && node.word == null) {
            parent.next[ch - 'a'] = null;
            parent.kids--;
        }
    }
}""",
   "python": """class Solution:
    def findWords(self, board, words):
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w
        R, C, found = len(board), len(board[0]), []

        def dfs(r, c, parent):
            ch = board[r][c]
            node = parent[ch]
            w = node.pop("$", None)
            if w is not None:
                found.append(w)
            board[r][c] = "#"
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < R and 0 <= nc < C and board[nr][nc] in node:
                    dfs(nr, nc, node)
            board[r][c] = ch
            if not node:
                parent.pop(ch)

        for r in range(R):
            for c in range(C):
                if board[r][c] in root:
                    dfs(r, c, root)
        return found""",
 },
 "wrong": {
   "note": "Reports a word every time it is traced and never clears it, so a word "
           "reachable along two paths appears twice.",
   "java": """import java.util.*;

class Solution {
    private static final class Node {
        final Node[] next = new Node[26];
        String word;
    }

    public List<String> findWords(char[][] board, String[] words) {
        Node root = new Node();
        for (String w : words) {
            Node cur = root;
            for (int i = 0; i < w.length(); i++) {
                int c = w.charAt(i) - 'a';
                if (cur.next[c] == null) cur.next[c] = new Node();
                cur = cur.next[c];
            }
            cur.word = w;
        }
        List<String> found = new ArrayList<>();
        for (int r = 0; r < board.length; r++)
            for (int c = 0; c < board[0].length; c++)
                dfs(board, r, c, root, found);
        return found;
    }

    private void dfs(char[][] b, int r, int c, Node parent, List<String> found) {
        if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] == '#') return;
        char ch = b[r][c];
        Node node = parent.next[ch - 'a'];
        if (node == null) return;
        if (node.word != null) found.add(node.word);
        b[r][c] = '#';
        dfs(b, r + 1, c, node, found);
        dfs(b, r - 1, c, node, found);
        dfs(b, r, c + 1, node, found);
        dfs(b, r, c - 1, node, found);
        b[r][c] = ch;
    }
}""",
 },
 "slow": {
   "note": "Correct, but runs Word Search once per word, re-walking shared prefixes from "
           "every cell for every word.",
   "java": """import java.util.*;

class Solution {
    public List<String> findWords(char[][] board, String[] words) {
        List<String> found = new ArrayList<>();
        for (String w : words) if (exist(board, w)) found.add(w);
        return found;
    }

    private boolean exist(char[][] b, String w) {
        for (int r = 0; r < b.length; r++)
            for (int c = 0; c < b[0].length; c++)
                if (dfs(b, w, r, c, 0)) return true;
        return false;
    }

    private boolean dfs(char[][] b, String w, int r, int c, int i) {
        if (i == w.length()) return true;
        if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i))
            return false;
        char keep = b[r][c];
        b[r][c] = '#';
        boolean ok = dfs(b, w, r + 1, c, i + 1) || dfs(b, w, r - 1, c, i + 1)
                  || dfs(b, w, r, c + 1, i + 1) || dfs(b, w, r, c - 1, i + 1);
        b[r][c] = keep;
        return ok;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "ROSETTA CORPUS",
 "title": "End of Chapter Ten",
 "text": "The lexicon is indexed and the inscription is read.\n\n"
         "It was never a greeting. Laid out in rows, the words on the hull are entries in a "
         "table: a star, a heading, a date, and a glyph the linguists finally translate as "
         "'wake'. Hundreds of entries, some of them older than the human species.\n\n"
         "A ship that bends space to move leaves its wake behind it — a scar in the vacuum "
         "that does not heal, pointing back the way it came and forward the way it went. "
         "Whoever grew the seed bank has been watching those scars for a very long time, "
         "and writing down where they lead.\n\n"
         "Some of the wakes cross. Some end at stars that are no longer there.\n\n"
         "One of them ends here.\n\n"
         "The director asks for the whole table as a map: every wake, every crossing, every "
         "star that can be reached from every other. Before someone else reads it first."
}

if __name__ == "__main__":
    apply(10, MISSIONS, cinematic=CINEMATIC)
