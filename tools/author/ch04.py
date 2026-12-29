#!/usr/bin/env python3
"""Chapter 4 — THE STAIRCASE, all 6 missions.

Every large expectation is computed by a helper below, and each helper is first
cross-checked against an independent brute force on random small inputs.
"""
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from authorlib import apply  # noqa: E402

rng = random.Random(4)


# ----------------------------------------------------- expectation helpers

def valid_brute(s):
    """Independent of any stack: strip adjacent pairs until nothing changes."""
    prev = None
    while prev != s:
        prev = s
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return s == ""


def valid_stack(s):
    pair, st = {")": "(", "]": "[", "}": "{"}, []
    for c in s:
        if c in pair:
            if not st or st.pop() != pair[c]:
                return False
        else:
            st.append(c)
    return not st


def min_stack_sim(ops, args):
    st, out = [], []
    for op, a in zip(ops, args):
        if op == "MinStack":
            out.append(None)
        elif op == "push":
            st.append(a[0])
            out.append(None)
        elif op == "pop":
            st.pop()
            out.append(None)
        elif op == "top":
            out.append(st[-1])
        else:
            out.append(min(st))
    return out


def min_stack_case(n_ops, lo, hi):
    ops, args, size = ["MinStack"], [[]], 0
    for _ in range(n_ops):
        choice = rng.random()
        if size == 0 or choice < 0.45:
            ops.append("push")
            args.append([rng.randint(lo, hi)])
            size += 1
        elif choice < 0.65:
            ops.append("pop")
            args.append([])
            size -= 1
        elif choice < 0.82:
            ops.append("top")
            args.append([])
        else:
            ops.append("getMin")
            args.append([])
    return {"ops": ops, "args": args, "out": min_stack_sim(ops, args)}


def rpn(tokens):
    st = []
    for t in tokens:
        if t in ("+", "-", "*", "/"):
            b, a = st.pop(), st.pop()
            if t == "+":
                st.append(a + b)
            elif t == "-":
                st.append(a - b)
            elif t == "*":
                st.append(a * b)
            else:
                q = abs(a) // abs(b)
                st.append(q if (a >= 0) == (b > 0) or a == 0 else -q)
        else:
            st.append(int(t))
    return st[0]


def daily_brute(t):
    ans = [0] * len(t)
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            if t[j] > t[i]:
                ans[i] = j - i
                break
    return ans


def daily_stack(t):
    ans, st = [0] * len(t), []
    for i, v in enumerate(t):
        while st and t[st[-1]] < v:
            j = st.pop()
            ans[j] = i - j
        st.append(i)
    return ans


def fleets(target, pos, spd):
    """Exact rational arrival times, so no floating point in the expectation."""
    lead, count = None, 0
    for p, s in sorted(zip(pos, spd), reverse=True):
        t = Fraction(target - p, s)
        if lead is None or t > lead:
            count, lead = count + 1, t
    return count


def fleets_brute(target, pos, spd):
    """A car leads a fleet iff it arrives later than every car ahead of it."""
    times = [Fraction(target - p, s) for p, s in zip(pos, spd)]
    count = 0
    for i, p in enumerate(pos):
        ahead = [times[j] for j, q in enumerate(pos) if q > p]
        if not ahead or times[i] > max(ahead):
            count += 1
    return count


def lra_brute(h):
    best = 0
    for i in range(len(h)):
        m = h[i]
        for j in range(i, len(h)):
            m = min(m, h[j])
            best = max(best, m * (j - i + 1))
    return best


def lra_stack(h):
    st, best = [], 0
    for i, v in enumerate(h + [0]):
        start = i
        while st and st[-1][1] > v:
            idx, hh = st.pop()
            best = max(best, hh * (i - idx))
            start = idx
        st.append((start, v))
    return best


# Cross-check every fast helper against its brute force before trusting it.
for _ in range(300):
    n = rng.randint(1, 12)
    t = [rng.randint(30, 40) for _ in range(n)]
    assert daily_stack(t) == daily_brute(t), t
    h = [rng.randint(0, 9) for _ in range(n)]
    assert lra_stack(h) == lra_brute(h), h
    target = rng.randint(n + 1, 40)
    pos = rng.sample(range(target), n)
    spd = [rng.randint(1, 6) for _ in range(n)]
    assert fleets(target, pos, spd) == fleets_brute(target, pos, spd), (target, pos, spd)
    s = "".join(rng.choice("()[]{}") for _ in range(rng.randint(0, 10)))
    assert valid_stack(s) == valid_brute(s), s

# ------------------------------------------------------------ stress inputs

PARENS_DEEP = "(" * 5000 + ")" * 5000
PARENS_MIXED = "([{" * 1666 + "}])" * 1666
PARENS_ODD = "()" * 4999 + "("
RPN_LONG = ["1"] + ["1", "+"] * 4999
TEMPS_FLAT = [50] * 99999 + [51]
TEMPS_RANDOM = [rng.randint(30, 100) for _ in range(60000)]
FLEET_N = 100000
FLEET_TARGET = 1000000
FLEET_POS = rng.sample(range(FLEET_TARGET), FLEET_N)
FLEET_SPD = [rng.randint(1, 1000000) for _ in range(FLEET_N)]
HIST_FLAT = [10000] * 100000
HIST_WAVE = [(i * 7919) % 10001 for i in range(100000)]


MISSIONS = [

# ------------------------------------------------------------------ 1
{
 "id": "valid-parentheses",
 "story": {
   "title": "The Mis-Nested Stage",
   "brief": "<p>The Staircase probe is not built so much as packed. Each sail stage folds "
            "inside the last, and the assembly manifest records every coupling as an "
            "opener and a closer: structural, power, data.</p>"
            "<p>A stage that closes before the stage inside it has closed is mis-nested. On "
            "the pad it looks fine. Under the first detonation it tears itself apart, and it "
            "takes every stage outside it along.</p>"
            "<p>Somewhere in the manifest is the stage the last engineer warned you about.</p>",
   "directive": "Verify the manifest: every coupling must close in the reverse order it opened.",
   "reward": "Stage 41's power coupling closes inside its own structural frame. The "
             "engineer who flagged it was reassigned the next morning. The manifest was "
             "signed off with the error in it, by someone with a higher clearance than yours."
 },
 "spec": {
   "statement": "<p>Given a string <code>s</code> containing only the characters "
                "<code>'('</code>, <code>')'</code>, <code>'['</code>, <code>']'</code>, "
                "<code>'{'</code> and <code>'}'</code>, decide whether it is valid.</p>"
                "<p>It is valid when every opening bracket is closed by a bracket of the "
                "<strong>same type</strong>, brackets close in the <strong>correct "
                "order</strong>, and every closing bracket has a matching opener.</p>",
   "examples": [
     {"input": 's = "()"', "output": "true", "explain": None},
     {"input": 's = "()[]{}"', "output": "true", "explain": None},
     {"input": 's = "(]"', "output": "false", "explain": "')' would be needed to close '('."},
     {"input": 's = "([])"', "output": "true", "explain": "The inner pair closes first."},
   ],
   "constraints": ["1 <= s.length <= 10^4", "s consists only of the six bracket characters"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public boolean isValid(String s) {\n        \n    }\n}",
   "python": "class Solution:\n    def isValid(self, s: str) -> bool:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "isValid",
   "args": ["s"], "arg_types": {"s": "string"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"s": x}, "out": valid_brute(x), **({"visible": True} if vis else {})}
   for x, vis in [("()", True), ("()[]{}", True), ("(]", True), ("([])", True),
                  ("([)]", False), ("]", False), ("(((", False), ("{[]}", False),
                  ("){", False), (PARENS_DEEP, False), (PARENS_MIXED, False),
                  (PARENS_ODD, False)]
 ],
 "hints": [
   "The most recent unclosed opener is the only one allowed to close next. Which data "
   "structure hands you the most recent item first?",
   "Push every opener onto a stack. When a closer arrives, the top of the stack must be its "
   "matching opener — if it is, pop it; if it is not, or the stack is empty, the string is "
   "invalid.",
   "A neat trick: push the *expected closer* instead of the opener ('(' pushes ')'), so a "
   "closer only has to equal the popped value. Finish by checking the stack is empty — "
   "'(((' has no mismatch, just leftovers. Counting brackets per type is not enough: "
   "\"([)]\" has balanced counts and is still invalid.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "stack-scan",
 "viz_input": {"s": "{[()()]}"},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public boolean isValid(String s) {
        Deque<Character> st = new ArrayDeque<>();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '(') st.push(')');
            else if (c == '[') st.push(']');
            else if (c == '{') st.push('}');
            else if (st.isEmpty() || st.pop() != c) return false;
        }
        return st.isEmpty();
    }
}""",
   "python": """class Solution:
    def isValid(self, s):
        pair = {")": "(", "]": "[", "}": "{"}
        st = []
        for c in s:
            if c in pair:
                if not st or st.pop() != pair[c]:
                    return False
            else:
                st.append(c)
        return not st""",
 },
 "wrong": {
   "note": "Counts each bracket type independently, so \"([)]\" — balanced counts, wrong "
           "order — is accepted.",
   "java": """class Solution {
    public boolean isValid(String s) {
        int a = 0, b = 0, c = 0;
        for (char ch : s.toCharArray()) {
            if (ch == '(') a++; else if (ch == ')') a--;
            else if (ch == '[') b++; else if (ch == ']') b--;
            else if (ch == '{') c++; else if (ch == '}') c--;
            if (a < 0 || b < 0 || c < 0) return false;
        }
        return a == 0 && b == 0 && c == 0;
    }
}""",
 },
},

# ------------------------------------------------------------------ 2
{
 "id": "min-stack",
 "story": {
   "title": "The Weakest Stage",
   "brief": "<p>Stages go onto the test stand in assembly order and come off in reverse. "
            "Between those moves, the stress rig fires — and it has to be tuned to the "
            "<em>weakest</em> stage currently on the stand, every single time.</p>"
            "<p>The old rig software rescans the whole stack before each shot. With three "
            "thousand shots a day it has become the bottleneck of the entire program.</p>"
            "<p>You need a stack that answers \"what is the weakest stage on me right now\" "
            "instantly, however much has been pushed and popped.</p>",
   "directive": "Build a stack with push, pop, top and getMin — all O(1).",
   "reward": "The rig now fires every forty seconds. On the second night it reports the "
             "weakest stage in the final stack is rated for 3.1 g. The flight plan calls for "
             "3.4 g bursts. You file the discrepancy. The flight plan does not change."
 },
 "spec": {
   "statement": "<p>Design a stack that supports pushing, popping, reading the top, and "
                "retrieving the minimum element — each in <strong>constant time</strong>.</p>"
                "<p>Implement <code>MinStack</code>:</p>"
                "<ul>"
                "<li><code>MinStack()</code> initialises an empty stack.</li>"
                "<li><code>void push(int val)</code> pushes <code>val</code>.</li>"
                "<li><code>void pop()</code> removes the top element.</li>"
                "<li><code>int top()</code> returns the top element.</li>"
                "<li><code>int getMin()</code> returns the minimum element in the stack.</li>"
                "</ul>",
   "examples": [
     {"input": '["MinStack","push","push","push","getMin","pop","top","getMin"]\n'
                '[[],[-2],[0],[-3],[],[],[],[]]',
      "output": "[null,null,null,null,-3,null,0,-2]",
      "explain": "After popping -3, the minimum reverts to -2."},
   ],
   "constraints": ["-2^31 <= val <= 2^31 - 1",
                   "pop, top and getMin are only called on a non-empty stack",
                   "At most 3 * 10^4 calls in total"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass MinStack {\n\n    public MinStack() {\n        \n    }\n\n    public void push(int val) {\n        \n    }\n\n    public void pop() {\n        \n    }\n\n    public int top() {\n        \n    }\n\n    public int getMin() {\n        \n    }\n}",
   "python": "class MinStack:\n\n    def __init__(self):\n        pass\n\n    def push(self, val: int) -> None:\n        pass\n\n    def pop(self) -> None:\n        pass\n\n    def top(self) -> int:\n        pass\n\n    def getMin(self) -> int:\n        pass",
 },
 "judge": {
   "kind": "design", "design_class": "MinStack", "void_ops": ["push", "pop"],
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"ops": ["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"],
    "args": [[], [-2], [0], [-3], [], [], [], []],
    "out": [None, None, None, None, -3, None, 0, -2], "visible": True},
   {"ops": ["MinStack", "push", "push", "getMin", "pop", "getMin"],
    "args": [[], [1], [0], [], [], []],
    "out": [None, None, None, 0, None, 1]},
   # Duplicate minimums: popping one copy must leave the other in force.
   {"ops": ["MinStack", "push", "push", "push", "getMin", "pop", "getMin", "pop", "getMin"],
    "args": [[], [0], [1], [0], [], [], [], [], []],
    "out": [None, None, None, None, 0, None, 0, None, 0]},
   {"ops": ["MinStack", "push", "push", "getMin", "top"],
    "args": [[], [2147483647], [-2147483648], [], []],
    "out": [None, None, None, -2147483648, -2147483648]},
   min_stack_case(300, -50, 50),
   min_stack_case(500, -2147483648, 2147483647),
   min_stack_case(700, 0, 5),
 ],
 "hints": [
   "Pushing is easy to make O(1). The problem is the minimum after a pop: once the "
   "smallest value leaves, what was the minimum *before* it arrived?",
   "Remember the answer at every height. Alongside each value, store the minimum of the "
   "stack at the moment it was pushed — then popping restores the previous minimum for free.",
   "Keep a second stack of running minimums: push min(val, mins.top) on every push and pop "
   "both stacks together. Using a single global 'min' variable fails as soon as the "
   "minimum is popped. And watch duplicates: if your mins stack only grows on a *strictly* "
   "smaller value, popping one of two equal minimums breaks it.",
 ],
 "complexity": {"time": "O(1)", "space": "O(n)"},
 "viz": "stack-scan", "viz_input": {"mode": "minstack", "ops": ["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"], "args": [[], [-2], [0], [-3], [], [], [], []]},
 "reference": {
   "java": """import java.util.*;

class MinStack {
    private final Deque<Integer> st = new ArrayDeque<>();
    private final Deque<Integer> mins = new ArrayDeque<>();

    public MinStack() {}

    public void push(int val) {
        st.push(val);
        mins.push(mins.isEmpty() ? val : Math.min(val, mins.peek()));
    }

    public void pop() {
        st.pop();
        mins.pop();
    }

    public int top() {
        return st.peek();
    }

    public int getMin() {
        return mins.peek();
    }
}""",
   "python": """class MinStack:

    def __init__(self):
        self.st = []
        self.mins = []

    def push(self, val):
        self.st.append(val)
        self.mins.append(val if not self.mins else min(val, self.mins[-1]))

    def pop(self):
        self.st.pop()
        self.mins.pop()

    def top(self):
        return self.st[-1]

    def getMin(self):
        return self.mins[-1]""",
 },
 "wrong": {
   "note": "Tracks one global minimum that never recovers after the minimum is popped.",
   "java": """import java.util.*;

class MinStack {
    private final Deque<Integer> st = new ArrayDeque<>();
    private int min = Integer.MAX_VALUE;

    public MinStack() {}

    public void push(int val) {
        st.push(val);
        min = Math.min(min, val);
    }

    public void pop() {
        st.pop();
    }

    public int top() {
        return st.peek();
    }

    public int getMin() {
        return min;
    }
}""",
 },
},

# ------------------------------------------------------------------ 3
{
 "id": "evaluate-reverse-polish-notation",
 "story": {
   "title": "The Burn Sequence",
   "brief": "<p>The detonation timing computer is older than the program. It was salvaged "
            "from a decommissioned tracking station, and it speaks only postfix: operands "
            "first, operator after, no parentheses anywhere.</p>"
            "<p>Its programs compute the burn sequence — how many charges, how far apart, "
            "how long each sail stage has before the next shock arrives. Nobody alive wrote "
            "them.</p>"
            "<p>Evaluate them by hand, and check the machine's arithmetic before you trust it "
            "with a human life.</p>",
   "directive": "Evaluate the postfix expression. Division truncates toward zero.",
   "reward": "The sequence evaluates to 1,024 detonations. The machine's own log shows "
             "1,025. One charge on the manifest has no line in any program you can find — "
             "and it is scheduled for the moment the probe leaves the system."
 },
 "spec": {
   "statement": "<p>You are given an array of strings <code>tokens</code> that is an "
                "arithmetic expression in <strong>Reverse Polish Notation</strong>: each "
                "operator follows its two operands.</p>"
                "<p>Evaluate it and return the integer result. Valid operators are "
                "<code>+</code>, <code>-</code>, <code>*</code> and <code>/</code>; division "
                "between two integers <strong>truncates toward zero</strong>. The input is "
                "always a valid expression, there is no division by zero, and every "
                "intermediate value fits in a 32-bit integer.</p>",
   "examples": [
     {"input": 'tokens = ["2","1","+","3","*"]', "output": "9",
      "explain": "((2 + 1) * 3) = 9"},
     {"input": 'tokens = ["4","13","5","/","+"]', "output": "6",
      "explain": "(4 + (13 / 5)) = 4 + 2 = 6"},
     {"input": 'tokens = ["10","6","9","3","+","-11","*","/","*","17","+","5","+"]',
      "output": "22", "explain": "6 / -132 truncates to 0, not -1."},
   ],
   "constraints": ["1 <= tokens.length <= 10^4",
                   "each token is an operator or an integer in [-200, 200]"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int evalRPN(String[] tokens) {\n        \n    }\n}",
   "python": "class Solution:\n    def evalRPN(self, tokens: list[str]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "evalRPN",
   "args": ["tokens"], "arg_types": {"tokens": "string[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 8},
 },
 "tests": [
   {"in": {"tokens": t}, "out": rpn(t), **({"visible": True} if vis else {})}
   for t, vis in [
       (["2", "1", "+", "3", "*"], True),
       (["4", "13", "5", "/", "+"], True),
       (["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"], True),
       (["7", "-2", "/"], False),
       (["-7", "2", "/"], False),
       (["0", "3", "/"], False),
       (["42"], False),
       (["3", "-4", "-", "5", "*"], False),
       (RPN_LONG, False),
   ]
 ],
 "hints": [
   "In postfix, an operator always applies to the two most recent values that have not been "
   "consumed yet. 'Most recent first' is a stack again.",
   "Scan left to right: push numbers; on an operator pop two values, apply it, and push the "
   "result back. The final stack holds exactly one value — the answer.",
   "Order matters for '-' and '/': the first value you pop is the RIGHT operand. And "
   "truncation is toward zero: 6 / -132 is 0, not -1. Java's '/' already truncates; in "
   "Python use int(a / b), because a // b floors.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "stack-scan", "viz_input": {"mode": "rpn", "tokens": ["4", "13", "5", "/", "+", "3", "-", "2", "*"]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int evalRPN(String[] tokens) {
        Deque<Integer> st = new ArrayDeque<>();
        for (String t : tokens) {
            switch (t) {
                case "+" -> st.push(st.pop() + st.pop());
                case "-" -> { int b = st.pop(), a = st.pop(); st.push(a - b); }
                case "*" -> st.push(st.pop() * st.pop());
                case "/" -> { int b = st.pop(), a = st.pop(); st.push(a / b); }
                default -> st.push(Integer.parseInt(t));
            }
        }
        return st.pop();
    }
}""",
   "python": """class Solution:
    def evalRPN(self, tokens):
        st = []
        for t in tokens:
            if t in ("+", "-", "*", "/"):
                b, a = st.pop(), st.pop()
                if t == "+":
                    st.append(a + b)
                elif t == "-":
                    st.append(a - b)
                elif t == "*":
                    st.append(a * b)
                else:
                    st.append(int(a / b))
            else:
                st.append(int(t))
        return st[0]""",
 },
 "wrong": {
   "note": "Floors instead of truncating, so 6 / -132 becomes -1 and example 3 returns 12.",
   "java": """import java.util.*;

class Solution {
    public int evalRPN(String[] tokens) {
        Deque<Integer> st = new ArrayDeque<>();
        for (String t : tokens) {
            switch (t) {
                case "+" -> st.push(st.pop() + st.pop());
                case "-" -> { int b = st.pop(), a = st.pop(); st.push(a - b); }
                case "*" -> st.push(st.pop() * st.pop());
                case "/" -> { int b = st.pop(), a = st.pop(); st.push(Math.floorDiv(a, b)); }
                default -> st.push(Integer.parseInt(t));
            }
        }
        return st.pop();
    }
}""",
 },
},

# ------------------------------------------------------------------ 4
{
 "id": "daily-temperatures",
 "story": {
   "title": "Thermal Hold",
   "brief": "<p>The sail film is a few hundred atoms thick. It can only be unfurled on a "
            "rising temperature — unroll it while the pad is cooling and it crazes like "
            "frost on glass.</p>"
            "<p>The pad log gives one reading per hour. For each hour, the launch director "
            "needs to know how many hours the crew would have to hold before the pad is "
            "warmer than it is right now. If it never gets warmer, the answer is zero.</p>"
            "<p>The log covers the whole campaign. Comparing every hour against every later "
            "hour will not finish before the window closes.</p>",
   "directive": "For each day, count the days until a strictly warmer one (0 if none).",
   "reward": "The longest hold in the whole campaign is nineteen hours. The launch window "
             "is twenty. Somebody picked that window knowing exactly how long the film "
             "would need — which means somebody planned this launch for that night only."
 },
 "spec": {
   "statement": "<p>Given an array of integers <code>temperatures</code> holding the daily "
                "temperatures, return an array <code>answer</code> where "
                "<code>answer[i]</code> is the number of days you have to wait after day "
                "<code>i</code> to get a <strong>strictly warmer</strong> temperature. If "
                "no future day is warmer, <code>answer[i] == 0</code>.</p>",
   "examples": [
     {"input": "temperatures = [73,74,75,71,69,72,76,73]",
      "output": "[1,1,4,2,1,1,0,0]", "explain": None},
     {"input": "temperatures = [30,40,50,60]", "output": "[1,1,1,0]", "explain": None},
     {"input": "temperatures = [30,60,90]", "output": "[1,1,0]", "explain": None},
   ],
   "constraints": ["1 <= temperatures.length <= 10^5", "30 <= temperatures[i] <= 100"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int[] dailyTemperatures(int[] temperatures) {\n        \n    }\n}",
   "python": "class Solution:\n    def dailyTemperatures(self, temperatures: list[int]) -> list[int]:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "dailyTemperatures",
   "args": ["temperatures"], "arg_types": {"temperatures": "int[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1000},
 },
 "tests": [
   {"in": {"temperatures": t}, "out": daily_stack(t), **({"visible": True} if vis else {})}
   for t, vis in [
       ([73, 74, 75, 71, 69, 72, 76, 73], True),
       ([30, 40, 50, 60], True),
       ([30, 60, 90], True),
       ([30, 30, 31], False),
       ([100], False),
       ([90, 80, 70], False),
       ([55, 38, 53, 81, 61, 93, 97, 32, 43, 78], False),
       # Stress: every day but the last waits until the very end. O(n^2) is ~5e9 steps.
       (TEMPS_FLAT, False),
       (TEMPS_RANDOM, False),
   ]
 ],
 "hints": [
   "Scanning forward from every day is O(n^2). Flip it around: when a warm day arrives, "
   "which earlier days does it settle at once?",
   "Keep the days that are still waiting on a stack. A new reading pops every waiting day "
   "colder than itself — those days have found their answer: today's index minus theirs.",
   "Push indices, not temperatures, so you can compute the wait. The stack always holds a "
   "non-increasing run of temperatures, so each day is pushed once and popped at most once "
   "— O(n) in total despite the inner while loop. Use a strict '<' when popping: an equal "
   "temperature is not warmer.",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "stack-scan",
 "viz_input": {"temperatures": [73, 74, 75, 71, 69, 72, 76, 73]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int[] dailyTemperatures(int[] temperatures) {
        int n = temperatures.length;
        int[] ans = new int[n];
        Deque<Integer> st = new ArrayDeque<>();
        for (int i = 0; i < n; i++) {
            while (!st.isEmpty() && temperatures[st.peek()] < temperatures[i]) {
                int j = st.pop();
                ans[j] = i - j;
            }
            st.push(i);
        }
        return ans;
    }
}""",
   "python": """class Solution:
    def dailyTemperatures(self, temperatures):
        ans = [0] * len(temperatures)
        st = []
        for i, t in enumerate(temperatures):
            while st and temperatures[st[-1]] < t:
                j = st.pop()
                ans[j] = i - j
            st.append(i)
        return ans""",
 },
 "wrong": {
   "note": "Pops on '<=' instead of '<', so an equal temperature counts as warmer: "
           "[30,30,31] returns [1,1,0] instead of [2,1,0].",
   "java": """import java.util.*;

class Solution {
    public int[] dailyTemperatures(int[] temperatures) {
        int n = temperatures.length;
        int[] ans = new int[n];
        Deque<Integer> st = new ArrayDeque<>();
        for (int i = 0; i < n; i++) {
            while (!st.isEmpty() && temperatures[st.peek()] <= temperatures[i]) {
                int j = st.pop();
                ans[j] = i - j;
            }
            st.push(i);
        }
        return ans;
    }
}""",
 },
 "slow": {
   "note": "Correct O(n^2) scan forward from every day; must die on the flat stress case.",
   "java": """class Solution {
    public int[] dailyTemperatures(int[] temperatures) {
        int n = temperatures.length;
        int[] ans = new int[n];
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                if (temperatures[j] > temperatures[i]) { ans[i] = j - i; break; }
            }
        }
        return ans;
    }
}""",
 },
},

# ------------------------------------------------------------------ 5
{
 "id": "car-fleet",
 "story": {
   "title": "Convoy",
   "brief": "<p>A thousand nuclear charges have to be in position along the flight path "
            "before the probe passes. Tugs haul them out along a single narrow corridor, "
            "each starting at a different distance and running at its own speed.</p>"
            "<p>No tug can overtake another in the corridor. A faster tug that catches a "
            "slower one simply falls in behind it, and from then on they move as one convoy "
            "at the slower speed. A tug that catches up exactly at the detonation line still "
            "counts as part of that convoy.</p>"
            "<p>Mission control needs to know how many separate convoys will reach the line "
            "— each one is a separate detonation window to schedule.</p>",
   "directive": "Count how many distinct fleets arrive at the target.",
   "reward": "Three convoys, not the four the plan assumed. One group of charges will arrive "
             "together and late. Whoever wrote the plan knew the corridor rules; this is not "
             "a mistake anyone on this program would make by accident."
 },
 "spec": {
   "statement": "<p><code>n</code> cars travel along a one-lane road toward mile "
                "<code>target</code>. Car <code>i</code> starts at mile "
                "<code>position[i]</code> and drives at <code>speed[i]</code> miles per "
                "hour.</p>"
                "<p>A car can never pass another car. If it catches up, it drives bumper to "
                "bumper at the slower car's speed, and the cars driving together form a "
                "<strong>fleet</strong>. A single car is also a fleet. A car that catches a "
                "fleet exactly at <code>target</code> joins it.</p>"
                "<p>Return the number of fleets that arrive at <code>target</code>.</p>",
   "examples": [
     {"input": "target = 12, position = [10,8,0,5,3], speed = [2,4,1,1,3]",
      "output": "3",
      "explain": "Cars at 10 and 8 meet at 12; the car at 0 travels alone; "
                 "cars at 5 and 3 meet at 6 and travel on together."},
     {"input": "target = 10, position = [3], speed = [3]", "output": "1", "explain": None},
     {"input": "target = 100, position = [0,2,4], speed = [4,2,1]", "output": "1",
      "explain": "Everyone catches the slowest car before the target."},
   ],
   "constraints": ["1 <= n <= 10^5", "0 < target <= 10^6",
                   "0 <= position[i] < target, all positions distinct",
                   "0 < speed[i] <= 10^6"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int carFleet(int target, int[] position, int[] speed) {\n        \n    }\n}",
   "python": "class Solution:\n    def carFleet(self, target: int, position: list[int], speed: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "carFleet",
   "args": ["target", "position", "speed"],
   "arg_types": {"target": "int", "position": "int[]", "speed": "int[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 10},
 },
 "tests": [
   {"in": {"target": tg, "position": ps, "speed": sp}, "out": fleets(tg, ps, sp),
    **({"visible": True} if vis else {})}
   for tg, ps, sp, vis in [
       (12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3], True),
       (10, [3], [3], True),
       (100, [0, 2, 4], [4, 2, 1], True),
       (10, [6, 8], [3, 2], False),
       (10, [0, 4], [2, 1], False),      # catches exactly at the target
       (10, [8, 6], [2, 4], False),      # identical arrival times
       (10, [0, 2, 4, 6, 8], [1, 1, 1, 1, 1], False),
       (FLEET_TARGET, FLEET_POS, FLEET_SPD, False),
   ]
 ],
 "hints": [
   "A car's fate depends only on the cars *ahead* of it. Process them from the one closest "
   "to the target backwards.",
   "Compute each car's arrival time if it drove alone: (target - position) / speed. Walking "
   "from the front, a car that would arrive no later than the fleet ahead of it gets stuck "
   "behind that fleet; one that would arrive strictly later starts a new fleet.",
   "Sort by position descending, keep the arrival time of the most recent fleet, and count "
   "every car whose time is strictly greater. Equal times merge — a car that catches up "
   "exactly at the target joins the fleet. Sorting makes it O(n log n). Processing cars in "
   "input order instead of position order is the classic bug.",
 ],
 "complexity": {"time": "O(n log n)", "space": "O(n)"},
 "viz": "stack-scan", "viz_input": {"mode": "fleet", "target": 12, "position": [10, 8, 0, 5, 3], "speed": [2, 4, 1, 1, 3]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int carFleet(int target, int[] position, int[] speed) {
        int n = position.length;
        Integer[] idx = new Integer[n];
        for (int i = 0; i < n; i++) idx[i] = i;
        Arrays.sort(idx, (a, b) -> Integer.compare(position[b], position[a]));
        int fleets = 0;
        double lead = -1;
        for (int i : idx) {
            double t = (double) (target - position[i]) / speed[i];
            if (t > lead) {
                fleets++;
                lead = t;
            }
        }
        return fleets;
    }
}""",
   "python": """class Solution:
    def carFleet(self, target, position, speed):
        fleets, lead = 0, -1.0
        for p, s in sorted(zip(position, speed), reverse=True):
            t = (target - p) / s
            if t > lead:
                fleets += 1
                lead = t
        return fleets""",
 },
 "wrong": {
   "note": "Walks the cars in input order instead of sorting by position, so the "
           "'who is ahead of whom' relationship is wrong: example 1 returns 2.",
   "java": """class Solution {
    public int carFleet(int target, int[] position, int[] speed) {
        int fleets = 0;
        double lead = -1;
        for (int i = 0; i < position.length; i++) {
            double t = (double) (target - position[i]) / speed[i];
            if (t > lead) {
                fleets++;
                lead = t;
            }
        }
        return fleets;
    }
}""",
 },
},

# ------------------------------------------------------------------ 6 (BOSS)
{
 "id": "largest-rectangle-in-histogram",
 "story": {
   "title": "The Sail Panel",
   "brief": "<p>The final stage needs one panel of sail — a single unbroken rectangle, "
            "because any seam would tear at the first shockwave.</p>"
            "<p>The fabrication strip has come out of the vapour deposition chamber uneven. "
            "Measured along its length, the usable height of the film rises and falls bar by "
            "bar. Any rectangle you cut must sit inside every bar it spans, so it can be no "
            "taller than the shortest of them.</p>"
            "<p>Find the largest panel the strip can give you. The strip is a hundred "
            "thousand bars long, and you do not get a second strip.</p>",
   "directive": "Return the area of the largest rectangle that fits under the histogram.",
   "reward": "The largest panel is exactly enough to accelerate a payload of 1.2 kilograms. "
             "Not a probe. Not instruments. A brain, in a sealed sphere, with nothing to "
             "talk to anyone through. That is what the Staircase was built to carry."
 },
 "spec": {
   "statement": "<p>Given an array of integers <code>heights</code> representing a "
                "histogram where every bar has width <code>1</code>, return the area of the "
                "<strong>largest rectangle</strong> that fits entirely inside the "
                "histogram.</p>",
   "examples": [
     {"input": "heights = [2,1,5,6,2,3]", "output": "10",
      "explain": "The bars of height 5 and 6 give a 5 x 2 rectangle."},
     {"input": "heights = [2,4]", "output": "4", "explain": None},
   ],
   "constraints": ["1 <= heights.length <= 10^5", "0 <= heights[i] <= 10^4"],
 },
 "starters": {
   "java": "import java.util.*;\n\nclass Solution {\n    public int largestRectangleArea(int[] heights) {\n        \n    }\n}",
   "python": "class Solution:\n    def largestRectangleArea(self, heights: list[int]) -> int:\n        pass",
 },
 "judge": {
   "kind": "function", "entry": "largestRectangleArea",
   "args": ["heights"], "arg_types": {"heights": "int[]"},
   "compare": "exact", "timeout": {"java": 8, "python": 10},
   "time_limit_ms": {"java": 100, "python": 1000},
 },
 "tests": [
   {"in": {"heights": h}, "out": lra_stack(h), **({"visible": True} if vis else {})}
   for h, vis in [
       ([2, 1, 5, 6, 2, 3], True),
       ([2, 4], True),
       ([0], False),
       ([5, 3, 3], False),
       ([1, 1, 1, 1], False),
       ([6, 2, 5, 4, 5, 1, 6], False),
       ([4, 2, 0, 3, 2, 5], False),
       # Stress: brute force over every span is ~5e9 steps on either of these.
       (HIST_FLAT, False),
       (HIST_WAVE, False),
   ]
 ],
 "hints": [
   "Every maximal rectangle is limited by its shortest bar. So for each bar, ask: how far "
   "can a rectangle of exactly this height stretch left and right?",
   "It stretches until it hits a strictly shorter bar on each side. Finding the nearest "
   "shorter bar to the left and right of every bar is the job of a monotonic stack.",
   "Keep a stack of indices with increasing heights. When a shorter bar arrives, pop: the "
   "popped bar's rectangle ends here, and starts just after the new top of the stack. Its "
   "width is i - stack.top - 1 (or i if the stack is empty). Append a sentinel bar of "
   "height 0 so everything left on the stack is flushed at the end. O(n).",
 ],
 "complexity": {"time": "O(n)", "space": "O(n)"},
 "viz": "stack-scan", "viz_input": {"mode": "histogram", "heights": [2, 1, 5, 6, 2, 3]},
 "reference": {
   "java": """import java.util.*;

class Solution {
    public int largestRectangleArea(int[] heights) {
        int n = heights.length, best = 0;
        Deque<Integer> st = new ArrayDeque<>();
        for (int i = 0; i <= n; i++) {
            int h = (i == n) ? 0 : heights[i];
            while (!st.isEmpty() && heights[st.peek()] > h) {
                int height = heights[st.pop()];
                int left = st.isEmpty() ? -1 : st.peek();
                best = Math.max(best, height * (i - left - 1));
            }
            st.push(i);
        }
        return best;
    }
}""",
   "python": """class Solution:
    def largestRectangleArea(self, heights):
        st, best = [], 0
        for i, h in enumerate(heights + [0]):
            start = i
            while st and st[-1][1] > h:
                idx, hh = st.pop()
                best = max(best, hh * (i - idx))
                start = idx
            st.append((start, h))
        return best""",
 },
 "wrong": {
   "note": "Takes the better of 'whole strip at the minimum height' and 'tallest single "
           "bar', missing every rectangle in between: [2,1,5,6,2,3] gives 6, not 10.",
   "java": """class Solution {
    public int largestRectangleArea(int[] heights) {
        int min = Integer.MAX_VALUE, max = 0;
        for (int h : heights) { min = Math.min(min, h); max = Math.max(max, h); }
        return Math.max(min * heights.length, max);
    }
}""",
 },
 "slow": {
   "note": "Correct O(n^2): grows every span with a running minimum. Must time out.",
   "java": """class Solution {
    public int largestRectangleArea(int[] heights) {
        int best = 0;
        for (int i = 0; i < heights.length; i++) {
            int m = Integer.MAX_VALUE;
            for (int j = i; j < heights.length; j++) {
                m = Math.min(m, heights[j]);
                best = Math.max(best, m * (j - i + 1));
            }
        }
        return best;
    }
}""",
 },
},
]

CINEMATIC = {
 "codename": "THE STAIRCASE",
 "title": "End of Chapter Four",
 "text": "Launch is at 03:12, on the only night the film could have been unrolled.\n\n"
         "The charges fire in sequence, a thousand and twenty-four of them, each one a "
         "small sun going off behind the sail. The probe climbs the staircase of light "
         "exactly as designed. For seventy-eight detonations it is the most beautiful thing "
         "you have ever seen.\n\n"
         "At detonation seventy-nine a cable on stage 41 parts. The probe slews. Mission "
         "control declares a trajectory failure and the room goes quiet the way rooms do "
         "when everyone has already started writing their statement.\n\n"
         "Except the deviation is too clean. A torn sail tumbles. This one turned — "
         "smoothly, deliberately — and the unaccounted 1,025th charge fired eleven minutes "
         "later, precisely on the new heading.\n\n"
         "You plot the heading at home, on paper, where no one can log it. It points back "
         "along the vector the lifeboat came from.\n\n"
         "Someone on this program sent a passenger toward the refugees we fired on. Someone "
         "who knew the stage would fail, and when.\n\n"
         "In the morning you are reassigned again: orbital analytics. Four centuries of "
         "Trisolaran astronomical records, and a question nobody has ever answered — when, "
         "exactly, does a Stable Era end?"
}

if __name__ == "__main__":
    apply(4, MISSIONS, cinematic=CINEMATIC)
