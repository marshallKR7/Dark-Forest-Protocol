# DARK FOREST PROTOCOL

The NeetCode 150, rebuilt as an 18-chapter hard-sci-fi campaign you play locally.

Real problem statements, real code, real test cases — wrapped in a continuous story
so that finishing the list feels like finishing something. Java is the default
language; Python is a switch away.

**macOS / Linux:**

```
./play
```

**Windows:**

```
play.bat
```

That's it — either one opens `http://127.0.0.1:7331/`.

### Requirements

- **Python 3.11+** on your PATH (`python3`/`python`, or the `py` launcher on Windows).
- **A JDK** (17+) — `javac` and `java` on your PATH, or `JAVA_HOME` set. Required
  even if you only plan to submit Python: the launcher builds the Java harness on
  first run and stops if it can't.

No installs beyond those: the backend is Python stdlib, the frontend is vanilla JS
with CodeMirror vendored in. The launcher builds the small Java harness on first run.

---

## What's here

| | |
|---|---|
| Chapters | 18, following NeetCode's own topic order |
| Problems | **all 150 authored and playable** |
| Test cases | 1895, including stress cases — 66 problems also reject a correct-but-too-slow solution |
| Languages | Java 17 (default) and Python 3.13 |
| Dependencies | **none** — Python stdlib + vendored CodeMirror |
| Network | never needed after setup |

Every problem checks the canonical LeetCode spec in both languages, and every one ships
with a deliberately broken solution that the tests are verified to catch.

---

## The loop

1. `./play` shows the **daily directive**: the next mission, plus any Sophon Echo
   reviews that have come due.
2. A mission opens with a **story briefing** on top and the canonical problem
   statement, examples and constraints below it. The spec is never disguised.
3. Write the solution. **Run** (⌘↵) checks the sample tests; **Submit** (⇧⌘↵)
   runs the full suite.
4. Before the suite runs you're asked to **declare time and space complexity**.
   Calling both correctly is +15% XP; getting it wrong costs nothing.
5. Clear it and you get XP, a rank bar, and a decoded **transmission fragment**.
   Clear a whole chapter and the story moves.

**XP** — Easy 100 / Medium 250 / Hard 500. First try ×1.5. Streak up to ×2.0 at
30 days. Hints cost 10 / 25 / 50%. Watching a visualizer before you solve costs 10%.

**Ranks** — Cadet → Operator → Analyst → Cryptographer → Strategist → Swordholder
→ Wallfacer.

**Sophon Echo** — solved problems resurface at 3 / 7 / 21 / 60 days for 30% XP.
This is the part that keeps you interview-ready rather than merely finished.

**Boss encounters** — every Hard problem opens as a full-screen droplet contact.

**Visualizers** — canvas animations of the *reference* algorithm on the example
input: hash-set scan, complement lookup, character tally, prefix/suffix sweep,
bucket-by-count, converging pointers, sliding window, stack scan, binary search,
linked-list pointers, tree traversal, heap, the backtracking search tree (with
pruned branches marked, or the board itself for Word Search and N-Queens), and the
trie (inserts, wildcard search, and board-plus-trie for Word Search II), and graphs
(grid floods, multi-source BFS, clone-with-a-map, topological order, union-find and
the word-ladder BFS), and weighted graphs (Dijkstra, Hierholzer's itinerary, Prim's
spanning tree, the min-max swim, the alien alphabet and stop-limited Bellman-Ford), and
1-D dynamic programming (each table filling left to right, palindromes growing from
their centres, LIS patience tails, reachable subset sums), and 2-D dynamic programming
(labelled tables filling in dependency order, from LCS and edit distance to burst
balloons and regex matching), and greedy sweeps (Kadane's running sum, jump frontiers,
the gas-station reset, forced groups, the open-count range for '*'), and intervals on a
timeline (insert, merge, keep-earliest-end, one lane per meeting room, the query sweep
with its min-heap), and math & geometry (in-place rotation, the spiral walk, two-pass
zeroing, repeated squaring, grade-school multiplication, squares from a diagonal), and
bit manipulation (XOR folds, n & (n - 1), the bits table, 32-bit reversal, gate-level
addition, overflow-checked digit reversal). Free once you've solved the problem.

**Earned tracks** — clearing a mission unlocks one curated track, chosen for that
story beat. Buttons open it in the Spotify desktop app (`spotify:` URI) or on the
web, or copy `Artist — Title`. All 150 missions have their own track (each
chapter also keeps a fallback for any mission added later), and the archive lives
at `/soundtrack`.

These are **search links, not hardcoded track ids** — a stale id 404s, a search
always lands you somewhere useful. Unearned picks are withheld by the API itself,
not just hidden in the UI, so they can't be read out of devtools.

**Ambient bed** — a speaker toggle in the top bar, or press **M**. It is
synthesised in the browser rather than streamed: a low detuned fifth, a filtered
pink-noise wind, and very slow filter sweeps. No audio files, so it works offline,
never loops audibly, and carries no licensing question.

Two presets: *Deep space* (drone only, nothing ever announces itself) and
*Listening post* (adds a sparse sonar ping every 10–25s). Default volume sits at
about **−30 dBFS** — measured, not guessed, via an offline render probe
(`Ambient.renderProbe()` in the console reports RMS, peak and clipping).

Browsers refuse to start audio without a user gesture. If it was on last session
the toggle shows `◌` and starts on your first click — it never silently fails.

---

## Layout

```
play                     launcher (pins python3.13 — python3 on PATH is a 3.8 shim)
server/
  app.py                 HTTP server, stdlib only, port 7331
  judge.py               dispatch, timeouts, verdicts
  runners/py_runner.py   Python execution
  runners/java_runner.py Java literal codegen + compile + run
  harness.py             ListNode/TreeNode/graph builders (Python side)
  compare.py             comparators, SHARED by both languages
  validators.py          problems where equality is the wrong question
  progress.py            sqlite: XP, ranks, streaks, echoes
  content.py             chapter loading + gating
javaharness/             compiled once into build/harness.jar
content/
  arc.json               chapters, rank ladder, XP curve
  chNN-*.json            story + spec + tests + hints per chapter
reference/               reference solutions (both languages) + wrong fixtures
tools/
  build_stubs.py         regenerate the 150 records; never clobbers authored content
  build_harness.py       compile the Java harness jar
  validate_content.py    the quality gate — see below
  author/chNN*.py        the authoring scripts; source of truth for content
web/                     vanilla HTML/CSS/JS, CodeMirror vendored in web/vendor/
  js/audio.js            procedural ambient bed (Web Audio, no assets)
  js/soundtrack.js       the earned-track archive
content/soundtrack.json  one track per mission + per-chapter fallbacks
data/progress.db         your progress (gitignored)
```

---

## The judge

Java has no stdlib JSON, and there's no Maven here. Rather than write a JSON
parser in Java *and* duplicate every validator in it, the flow is asymmetric:

- **Data in** — Java never parses anything. Python emits test data as Java
  *literals* (`int[] nums = {2,7,11,15};`).
- **Results out** — Java only *serializes*, via one recursive `Json.write`.
- **Comparison** — happens entirely in Python, shared by both languages. A
  problem therefore cannot pass in one language and fail in the other for
  harness reasons.

Inputs too large to be literals spill to flat side files read back by `Bulk.java`
— javac caps a method at 64KB of bytecode and a String constant at 64KB, and
stress cases blow through both.

**Complexity is enforced by data, not honour.** Where the intended complexity is
the point, the suite carries a stress case at the problem's maximum input size, and
the problem sets a **per-test time limit** (`time_limit_ms`). A correct answer that
blows the limit is reported as *too slow*.

A whole-suite timeout alone is not enough, and this was measured, not assumed:
Java's JIT runs an O(n²) scan over 10⁵ elements in roughly 0.5–1.5 s — about
10⁹–10¹⁰ simple steps per second — which fits inside any suite budget. Per call,
the reference takes ~5 ms against the brute force's ~500–1300 ms, so a ~100 ms
limit separates them with a wide margin on both sides.

Roughly 300ms per Java submit (javac ~225ms + JVM ~75ms); Python is ~30ms.

---

## Verifying content

```
python3.13 tools/validate_content.py          # everything
python3.13 tools/validate_content.py ch02     # one chapter
```

For every authored problem it asserts:

1. the schema is complete;
2. the reference solution passes 100% of its own tests **in both languages**;
3. the deliberately-wrong fixture **fails** — a suite that both a correct and a
   broken solution pass is proving nothing;
4. Java and Python agree test-for-test, which catches a codegen or serializer bug
   as distinct from a logic bug;
5. spec examples line up with real visible tests;
6. where a problem has a **slow fixture** — a *correct* brute force — it must be
   rejected as too slow, and only as too slow. That is what actually proves the
   stress case enforces the intended complexity, rather than claiming it.

Non-zero exit if anything fails. Run it after touching any content.

---

## Adding a chapter

Author it in `tools/author/chNN.py` (copy `ch04.py` — it's the most complete), then:

```
python3.13 tools/author/chNN.py
python3.13 tools/validate_content.py chNN
```

Two hard-won rules:

- **Compute expected values, never hand-type them for large inputs.** Three of
  Chapter 2's stress expectations were wrong on first write. `ch03.py` and
  `ch04.py` derive every one from a helper that is first cross-checked against an
  independent brute force on random small inputs — do that.
- **Prove complexity enforcement with a slow fixture.** Give stress-sensitive
  problems a correct brute force under `"slow"` and a `time_limit_ms`. Chapter 4's
  brute forces passed the old suite-level timeout until that check existed.

Two declarations the validator now insists on:

- `"limits"` — the problem's constraints as data (`"nums.length": [1, 10000]`,
  `"nums[i]": [-9999, 9999]`). Every test input is checked against them; four
  problems shipped or nearly shipped out-of-range stress data before this existed.
- `"void_ops"` on design problems — ops the interface declares `void` report null
  whatever the implementation returns, as on LeetCode. Otherwise an int-returning
  `pop()`, or an LRU cache inheriting `HashMap.put`, is marked wrong.

Long design op sequences (more than 200 ops) spill to a file. `OpsRunner.prepare`
resolves every method and coerces every argument *before* the timer starts, and
`OpsRunner.execute` runs only the user's calls — before that split, harness
dispatch cost ~55 ms per 150k ops, as much as a correct LRU cache, and swamped
the timing.

LeetCode names both the random-pointer node and the graph node `Node`. Problems
declare `"node_class": "random"` and the judge compiles LeetCode's exact `Node`
definition beside the solution, so a pasted LeetCode answer runs unchanged in
both languages.

Trees (Chapter 7) go up to 10^5 nodes and may be fully skewed, so:

- Big trees spill to a level-order side file (`Bulk.tree`), like big arrays.
- A recursive DFS is legal at that depth in both languages: Java runs with
  `-Xss64m`, and the Python runner executes in a thread with a 255 MiB stack and a
  raised recursion limit (Windows rejects 256 MiB or more).
- `"ret": "tree_val"` reports a node returned from inside the input (an LCA) by
  its value, as LeetCode prints it.
- Serialize/Deserialize runs each step on a fresh `Codec` and then poisons the
  original tree (`"fresh_instances"`, `"alias_probe": "tree"`), so stashing the
  input in a field and handing it back fails.
- `"root.nodes"` limits count real nodes, not the `null` holes in level order.

A failing design test (Chapters 4–8) shows both of LeetCode's input lines — the op
names and each op's arguments — so a hidden failure can be replayed by hand.

---

## Handy

```
DF150_PORT=8080 ./play        # different port
DF150_VERBOSE=1 ./play        # request logging
./play --no-browser           # don't auto-open
python3.13 tools/build_stubs.py    # re-derive the 150 records after editing arc.json
```

Progress lives in `data/progress.db`. Delete it to start the campaign over.

---

## License

[MIT](LICENSE) © 2026 Kaushtub Rawat — the game engine, story content, test
harness and solutions are yours to use, learn from and build on.

Bundled third-party code: **CodeMirror 5** (`web/vendor/`), MIT-licensed, vendored
unmodified for offline use — see [`web/vendor/LICENSE-CodeMirror`](web/vendor/LICENSE-CodeMirror).
The NeetCode 150 problem statements remain the property of their respective
authors; this project wraps them, it does not relicense them.
