/* Frame generators — each simulates the reference algorithm and records what it
   was thinking at every step. Pure data out; the engine draws it. */

const VIZ_PATTERNS = (() => {

  const cell = (text, state) => ({ text, state });
  const row = (items, caption) => ({ items, caption });

  /* ---------------------------------------------- hash set membership scan
     Contains Duplicate, Longest Consecutive Sequence */
  function hashSetScan({ nums }) {
    const a = nums.slice(0, 18);
    const seen = new Set();
    const frames = [];

    frames.push({
      row: row(a.map(v => cell(v, 'idle')), 'log'),
      side: { title: 'seen', entries: [] },
      note: 'Walk the array once. Before inserting a value, ask whether the set already has it.',
    });

    for (let i = 0; i < a.length; i++) {
      const dup = seen.has(a[i]);
      frames.push({
        row: row(a.map((v, j) => cell(v, j === i ? (dup ? 'miss' : 'active')
                                      : j < i ? 'done' : 'idle')), 'log'),
        pointers: [{ i, label: 'i' }],
        side: { title: 'seen', entries: [...seen].map(k => ({ k, tone: k === a[i] ? 'miss' : 'idle' })) },
        banner: dup ? { text: `${a[i]} is already in the set — duplicate found`, tone: 'miss' } : null,
        note: dup
          ? `<b>${a[i]}</b> was seen before. Return <b>true</b> immediately — no need to read the rest.`
          : `<b>${a[i]}</b> is new. Insert it and move on. Set lookups are O(1), so the whole scan is O(n).`,
      });
      if (dup) break;
      seen.add(a[i]);
    }
    return frames;
  }

  /* --------------------------------------------------- complement lookup
     Two Sum */
  function hashMapComplement({ nums, target }) {
    const a = nums.slice(0, 16);
    const seen = new Map();
    const frames = [];

    frames.push({
      row: row(a.map(v => cell(v, 'idle')), `nums · target = ${target}`),
      side: { title: 'value → index', entries: [] },
      note: `For each element you already know its partner: <b>${target} − nums[i]</b>. `
          + 'The map answers "have I seen that partner" in O(1).',
    });

    for (let i = 0; i < a.length; i++) {
      const want = target - a[i];
      const found = seen.has(want);
      frames.push({
        row: row(a.map((v, j) => cell(v, j === i ? 'active'
                                      : found && j === seen.get(want) ? 'hit'
                                      : j < i ? 'done' : 'idle')), `nums · target = ${target}`),
        pointers: found
          ? [{ i, label: 'i' }, { i: seen.get(want), label: 'j', tone: 'cyan' }]
          : [{ i, label: 'i' }],
        side: {
          title: 'value → index',
          entries: [...seen].map(([k, v]) => ({ k, v, tone: k === want ? 'hit' : 'idle' })),
        },
        banner: found
          ? { text: `${want} + ${a[i]} = ${target}  →  [${seen.get(want)}, ${i}]`, tone: 'hit' }
          : { text: `looking for ${target} − ${a[i]} = ${want}`, tone: 'active' },
        note: found
          ? `Partner <b>${want}</b> is in the map at index <b>${seen.get(want)}</b>. Answer: `
            + `<b>[${seen.get(want)}, ${i}]</b>.`
          : `<b>${want}</b> is not in the map yet. Store <b>${a[i]} → ${i}</b> and continue. `
            + 'Checking <i>before</i> inserting is what stops an element pairing with itself.',
      });
      if (found) break;
      seen.set(a[i], i);
    }
    return frames;
  }

  /* ------------------------------------------------------- character tally
     Valid Anagram */
  function charCount({ s, t }) {
    const A = s.slice(0, 14), B = t.slice(0, 14);
    const count = {};
    const frames = [];
    const entries = () => Object.keys(count).sort()
      .map(k => ({ k, v: count[k], tone: count[k] === 0 ? 'done' : count[k] > 0 ? 'active' : 'inwin' }));

    frames.push({
      row: row([...A].map(c => cell(c, 'idle')), 's'),
      row2: row([...B].map(c => cell(c, 'idle')), 't'),
      side: { title: 'tally', entries: [] },
      note: 'Increment for every character of <b>s</b>, decrement for every character of '
          + '<b>t</b>. If all counters land on zero, they are anagrams.',
    });

    for (let i = 0; i < Math.max(A.length, B.length); i++) {
      if (i < A.length) count[A[i]] = (count[A[i]] || 0) + 1;
      if (i < B.length) count[B[i]] = (count[B[i]] || 0) - 1;
      frames.push({
        row: row([...A].map((c, j) => cell(c, j === i ? 'active' : j < i ? 'done' : 'idle')), 's'),
        row2: row([...B].map((c, j) => cell(c, j === i ? 'inwin' : j < i ? 'done' : 'idle')), 't'),
        pointers: [{ i, label: '+' }],
        pointers2: [{ i, label: '−', tone: 'cyan' }],
        side: { title: 'tally', entries: entries() },
        note: `+1 for <b>${A[i] ?? '·'}</b>, −1 for <b>${B[i] ?? '·'}</b>. `
            + 'A fixed 26-slot array beats a hash map here — the alphabet is bounded.',
      });
    }

    const ok = Object.values(count).every(v => v === 0);
    frames.push({
      row: row([...A].map(c => cell(c, 'done')), 's'),
      row2: row([...B].map(c => cell(c, 'done')), 't'),
      side: { title: 'tally', entries: entries() },
      banner: { text: ok ? 'every counter is zero → anagram' : 'a counter is non-zero → not an anagram',
                tone: ok ? 'hit' : 'miss' },
      note: ok ? 'Same multiset of characters. Return <b>true</b>.'
               : 'The tallies do not cancel. Return <b>false</b>.',
    });
    return frames;
  }

  /* -------------------------------------------------- prefix/suffix sweep
     Product of Array Except Self */
  function prefixSuffix({ nums }) {
    const a = nums.slice(0, 12);
    const n = a.length;
    const out = new Array(n).fill(1);
    const frames = [];

    frames.push({
      row: row(a.map(v => cell(v, 'idle')), 'nums'),
      row2: row(out.map(v => cell(v, 'idle')), 'answer'),
      note: 'The product of everything except i splits into two halves: everything left of '
          + 'i, and everything right of i. Two sweeps, no division.',
    });

    let pre = 1;
    for (let i = 0; i < n; i++) {
      out[i] = pre;
      frames.push({
        row: row(a.map((v, j) => cell(v, j < i ? 'hit' : j === i ? 'active' : 'idle')), 'nums'),
        row2: row(out.map((v, j) => cell(v, j === i ? 'active' : j < i ? 'done' : 'idle')), 'answer'),
        pointers: [{ i, label: 'i' }],
        banner: { text: `pass 1 → prefix product before index ${i} = ${pre}`, tone: 'active' },
        note: `answer[${i}] = product of everything to the <b>left</b> = <b>${pre}</b>. `
            + 'Nothing to the right has been folded in yet.',
      });
      pre *= a[i];
    }

    let suf = 1;
    for (let i = n - 1; i >= 0; i--) {
      out[i] *= suf;
      frames.push({
        row: row(a.map((v, j) => cell(v, j > i ? 'inwin' : j === i ? 'active' : 'done')), 'nums'),
        row2: row(out.map((v, j) => cell(v, j === i ? 'hit' : j > i ? 'done' : 'idle')), 'answer'),
        pointers: [{ i, label: 'i', tone: 'cyan' }],
        banner: { text: `pass 2 → suffix product after index ${i} = ${suf}`, tone: 'inwin' },
        note: `answer[${i}] × <b>${suf}</b> = <b>${out[i]}</b>. One running variable carries `
            + 'the whole right-hand side, so space stays O(1) beyond the output.',
      });
      suf *= a[i];
    }

    frames.push({
      row: row(a.map(v => cell(v, 'done')), 'nums'),
      row2: row(out.map(v => cell(v, 'hit')), 'answer'),
      banner: { text: 'two passes, no division, O(n) time', tone: 'hit' },
      note: 'Every entry is the product of its left half times its right half.',
    });
    return frames;
  }

  /* ------------------------------------------------------- bucket by count
     Top K Frequent Elements */
  function bucketCount({ nums, k }) {
    const a = nums.slice(0, 16);
    const count = new Map();
    const frames = [];

    for (let i = 0; i < a.length; i++) {
      count.set(a[i], (count.get(a[i]) || 0) + 1);
      frames.push({
        row: row(a.map((v, j) => cell(v, j === i ? 'active' : j < i ? 'done' : 'idle')), 'nums'),
        pointers: [{ i, label: 'i' }],
        side: { title: 'counts', entries: [...count].map(([kk, v]) => ({ k: kk, v,
                 tone: kk === a[i] ? 'active' : 'idle' })) },
        note: 'Step 1 — tally occurrences in a hash map. O(n).',
      });
    }

    const maxC = Math.max(...count.values());
    const buckets = Array.from({ length: maxC + 1 }, () => []);
    for (const [v, c] of count) buckets[c].push(v);

    frames.push({
      row: row(buckets.map((b, c) => cell(b.length ? b.join(',') : '·',
               b.length ? 'inwin' : 'idle')), 'buckets — index = occurrence count'),
      side: { title: 'counts', entries: [...count].map(([kk, v]) => ({ k: kk, v })) },
      banner: { text: 'step 2 — bucket by count, not by value', tone: 'inwin' },
      note: 'A count can never exceed <b>n</b>, so buckets[c] can hold every value seen '
          + 'exactly c times. That bound is what removes the comparison sort.',
    });

    const out = [];
    for (let c = maxC; c >= 1 && out.length < k; c--) {
      for (const v of buckets[c]) {
        if (out.length === k) break;
        out.push(v);
        frames.push({
          row: row(buckets.map((b, ci) => cell(b.length ? b.join(',') : '·',
                   ci === c ? 'hit' : b.length ? 'inwin' : 'idle')),
                   'buckets — walking down from the highest count'),
          side: { title: `answer (k=${k})`, entries: out.map(x => ({ k: x, tone: 'hit' })) },
          banner: { text: `count ${c} → take ${v}`, tone: 'hit' },
          note: `Collected <b>${out.length}</b> of <b>${k}</b>. Walking buckets high-to-low `
              + 'is O(n) total, beating the O(n log n) of sorting the tally.',
        });
      }
    }
    return frames;
  }

  /* ------------------------------------------------- converging pointers
     Chapter 2 */
  function twoPointer({ nums, s, target }) {
    const a = s ? [...s] : (nums || []).slice(0, 18);
    let lo = 0, hi = a.length - 1;
    const frames = [];
    const isNum = !s;

    frames.push({
      row: row(a.map(v => cell(v, 'idle')), s ? 's' : 'nums'),
      pointers: [{ i: lo, label: 'L' }, { i: hi, label: 'R', tone: 'cyan' }],
      note: 'Start at both ends and move inward. Each step eliminates a whole band of '
          + 'candidates, which is why one pass is enough.',
    });

    let guard = 0;
    while (lo < hi && guard++ < 40) {
      const sum = isNum ? a[lo] + a[hi] : null;
      const hit = isNum ? sum === target : a[lo] === a[hi];
      frames.push({
        row: row(a.map((v, j) => cell(v, j === lo || j === hi ? (hit ? 'hit' : 'active')
                                      : j < lo || j > hi ? 'done' : 'idle')), s ? 's' : 'nums'),
        pointers: [{ i: lo, label: 'L' }, { i: hi, label: 'R', tone: 'cyan' }],
        banner: isNum
          ? { text: `${a[lo]} + ${a[hi]} = ${sum}  ${sum === target ? '= ' : sum < target ? '< ' : '> '}${target}`,
              tone: hit ? 'hit' : 'active' }
          : { text: `'${a[lo]}' vs '${a[hi]}'`, tone: hit ? 'hit' : 'miss' },
        note: isNum
          ? (hit ? 'Sum matches the target — done.'
                 : sum < target
                   ? 'Sum is too small, and R already holds the largest remaining value. '
                     + 'The only way up is to <b>advance L</b>.'
                   : 'Sum is too large, and L already holds the smallest remaining value. '
                     + 'The only way down is to <b>retreat R</b>.')
          : (hit ? 'Characters match — move both inward.'
                 : 'Mismatch — this is not a palindrome.'),
      });
      if (isNum) {
        if (hit) break;
        if (sum < target) lo++; else hi--;
      } else {
        if (!hit) break;
        lo++; hi--;
      }
    }
    return frames;
  }

  /* ------------------------------------------------------- sliding window
     Chapter 3 */
  function slidingWindow({ s, nums }) {
    const a = s ? [...s] : (nums || []).slice(0, 20);
    const frames = [];
    const inWin = new Map();
    let lo = 0, best = 0, bestAt = [0, -1];

    frames.push({
      row: row(a.map(v => cell(v, 'idle')), s ? 's' : 'nums'),
      window: { lo: 0, hi: -1 },
      side: { title: 'window contents', entries: [] },
      note: 'Grow the window on the right. When it becomes invalid, shrink from the left — '
          + 'never restart. Each index enters and leaves at most once, so it is O(n).',
    });

    for (let hi = 0; hi < a.length; hi++) {
      inWin.set(a[hi], (inWin.get(a[hi]) || 0) + 1);
      frames.push({
        row: row(a.map((v, j) => cell(v, j === hi ? 'active'
                                      : j >= lo && j < hi ? 'inwin' : 'done')), s ? 's' : 'nums'),
        window: { lo, hi },
        pointers: [{ i: lo, label: 'L' }, { i: hi, label: 'R', tone: 'cyan' }],
        side: { title: 'window contents',
                entries: [...inWin].filter(([, c]) => c > 0)
                  .map(([k, c]) => ({ k, v: c, tone: c > 1 ? 'miss' : 'idle' })) },
        banner: { text: `expand → window [${lo}, ${hi}], size ${hi - lo + 1}`, tone: 'inwin' },
        note: `Added <b>${a[hi]}</b> on the right.`,
      });

      while ((inWin.get(a[hi]) || 0) > 1) {
        inWin.set(a[lo], inWin.get(a[lo]) - 1);
        lo++;
        frames.push({
          row: row(a.map((v, j) => cell(v, j === hi ? 'active'
                                        : j >= lo && j < hi ? 'inwin' : 'done')), s ? 's' : 'nums'),
          window: { lo, hi },
          pointers: [{ i: lo, label: 'L' }, { i: hi, label: 'R', tone: 'cyan' }],
          side: { title: 'window contents',
                  entries: [...inWin].filter(([, c]) => c > 0).map(([k, c]) => ({ k, v: c })) },
          banner: { text: `duplicate → shrink to [${lo}, ${hi}]`, tone: 'miss' },
          note: 'The window broke its invariant, so <b>L</b> advances until it holds again. '
              + 'L never moves backwards — that is the whole trick.',
        });
      }

      if (hi - lo + 1 > best) { best = hi - lo + 1; bestAt = [lo, hi]; }
    }

    frames.push({
      row: row(a.map((v, j) => cell(v, j >= bestAt[0] && j <= bestAt[1] ? 'hit' : 'done')),
               s ? 's' : 'nums'),
      window: { lo: bestAt[0], hi: bestAt[1] },
      banner: { text: `best window = ${best}`, tone: 'hit' },
      note: `Longest valid window: indices ${bestAt[0]}–${bestAt[1]}, length <b>${best}</b>.`,
    });
    return frames;
  }

  /* ---------------------------------------------------------- stack scan
     Chapter 4: bracket matching (input.s) or a monotonic stack (input.temperatures) */
  function stackScan(input) {
    return input.s != null ? bracketScan(input.s) : monoStack(input.temperatures || []);
  }

  function bracketScan(s) {
    const a = [...s].slice(0, 16);
    const closes = { ')': '(', ']': '[', '}': '{' };
    const st = [];
    const frames = [];
    const view = () => ({ title: 'stack (top first)',
      entries: [...st].reverse().map((k, ix) => ({ k, tone: ix === 0 ? 'active' : 'idle' })) });

    frames.push({
      row: row(a.map(c => cell(c, 'idle')), 'manifest'),
      side: view(),
      note: 'Openers go on the stack. Every closer must match whatever is on top — last on, first off.',
    });

    for (let i = 0; i < a.length; i++) {
      const c = a[i];
      const isClose = c in closes;
      let bad = false;
      if (isClose) {
        if (st.length && st[st.length - 1] === closes[c]) st.pop();
        else bad = true;
      } else {
        st.push(c);
      }
      frames.push({
        row: row(a.map((x, j) => cell(x, j === i ? (bad ? 'miss' : isClose ? 'hit' : 'active')
                                       : j < i ? 'done' : 'idle')), 'manifest'),
        pointers: [{ i, label: 'i' }],
        side: view(),
        banner: bad ? { text: `'${c}' cannot close '${st[st.length - 1] ?? 'nothing'}' — mis-nested`,
                        tone: 'miss' } : null,
        note: bad ? 'The closer does not match the top of the stack. Return <b>false</b>.'
            : isClose ? `<b>${c}</b> closes the opener on top. Pop it.`
            : `<b>${c}</b> opens a stage. Push it.`,
      });
      if (bad) return frames;
    }

    const ok = st.length === 0;
    frames.push({
      row: row(a.map(x => cell(x, 'done')), 'manifest'),
      side: view(),
      banner: { text: ok ? 'stack empty → every stage closed in order'
                         : 'openers left on the stack → not valid', tone: ok ? 'hit' : 'miss' },
      note: ok ? 'Return <b>true</b>.' : 'Unclosed openers remain. Return <b>false</b>.',
    });
    return frames;
  }

  function monoStack(t) {
    const a = t.slice(0, 14);
    const ans = new Array(a.length).fill(0);
    const st = [];
    const frames = [];
    const view = () => ({ title: 'days still waiting',
      entries: [...st].reverse().map(j => ({ k: `day ${j}`, v: a[j] })) });

    frames.push({
      row: row(a.map(v => cell(v, 'idle')), 'temperatures'),
      row2: row(ans.map(v => cell(v, 'idle')), 'answer'),
      side: view(),
      note: 'Days that have not yet seen a warmer day wait on a stack. Their temperatures '
          + 'only decrease from bottom to top — that is what "monotonic" means.',
    });

    for (let i = 0; i < a.length; i++) {
      const resolved = [];
      while (st.length && a[st[st.length - 1]] < a[i]) {
        const j = st.pop();
        ans[j] = i - j;
        resolved.push(j);
      }
      st.push(i);
      frames.push({
        row: row(a.map((v, j) => cell(v, j === i ? 'active' : resolved.includes(j) ? 'hit'
                                       : st.includes(j) ? 'inwin' : 'done')), 'temperatures'),
        row2: row(ans.map((v, j) => cell(v, resolved.includes(j) ? 'hit' : 'idle')), 'answer'),
        pointers: [{ i, label: 'i' }],
        side: view(),
        note: resolved.length
          ? `<b>${a[i]}</b> is warmer than ${resolved.length} waiting day(s). Pop each one and `
            + 'record how long it waited.'
          : `<b>${a[i]}</b> is not warmer than the top of the stack. It waits too.`,
      });
    }

    frames.push({
      row: row(a.map(v => cell(v, 'done')), 'temperatures'),
      row2: row(ans.map(v => cell(v, 'hit')), 'answer'),
      side: view(),
      banner: { text: 'each day is pushed once and popped at most once → O(n)', tone: 'hit' },
      note: 'Days left on the stack never see a warmer day, so their answer stays 0.',
    });
    return frames;
  }

  /* ------------------------------------------------------- binary search
     Chapter 5: classic search (input.target) or rotated-array minimum (no target) */
  function binarySearch({ nums, target }) {
    const a = (nums || []).slice(0, 18);
    return target === undefined || target === null ? rotatedMin(a) : classicSearch(a, target);
  }

  function classicSearch(a, target) {
    let lo = 0, hi = a.length - 1;
    const frames = [];
    const cap = `sorted · target = ${target}`;
    const paint = (mid, found) => a.map((v, j) => cell(v,
      j === mid ? (found ? 'hit' : 'active') : (j < lo || j > hi) ? 'done' : 'inwin'));

    frames.push({
      row: row(a.map(v => cell(v, 'inwin')), cap),
      window: { lo, hi },
      pointers: [{ i: lo, label: 'lo' }, { i: hi, label: 'hi', tone: 'cyan' }],
      note: 'If the target is present, it is inside the bracket [lo, hi]. Every comparison '
          + 'throws away half of that bracket.',
    });

    while (lo <= hi) {
      const mid = lo + ((hi - lo) >> 1);
      const v = a[mid];
      const found = v === target;
      frames.push({
        row: row(paint(mid, found), cap),
        window: { lo, hi },
        pointers: [{ i: lo, label: 'lo' }, { i: mid, label: 'mid', tone: 'violet' },
                   { i: hi, label: 'hi', tone: 'cyan' }],
        banner: found ? { text: `a[${mid}] = ${v} → found`, tone: 'hit' }
                      : { text: `a[${mid}] = ${v} ${v < target ? '<' : '>'} ${target}`, tone: 'active' },
        note: found ? `Found at index <b>${mid}</b> after ${frames.length} look(s).`
            : v < target ? `Everything up to mid is too small. Discard it: <b>lo = ${mid + 1}</b>.`
            : `Everything from mid onward is too big. Discard it: <b>hi = ${mid - 1}</b>.`,
      });
      if (found) return frames;
      if (v < target) lo = mid + 1; else hi = mid - 1;
    }

    frames.push({
      row: row(a.map(v => cell(v, 'done')), cap),
      banner: { text: 'lo passed hi → the target is not present', tone: 'miss' },
      note: 'The bracket is empty. Return <b>-1</b>.',
    });
    return frames;
  }

  function rotatedMin(a) {
    let lo = 0, hi = a.length - 1;
    const frames = [];
    const cap = 'rotated sorted array';
    frames.push({
      row: row(a.map(v => cell(v, 'inwin')), cap),
      window: { lo, hi },
      pointers: [{ i: lo, label: 'lo' }, { i: hi, label: 'hi', tone: 'cyan' }],
      note: 'Two sorted runs back to back. The minimum is where the second run starts. '
          + 'Compare mid with the RIGHT end of the bracket.',
    });

    while (lo < hi) {
      const mid = lo + ((hi - lo) >> 1);
      const goRight = a[mid] > a[hi];
      frames.push({
        row: row(a.map((v, j) => cell(v, j === mid ? 'active'
                                       : (j < lo || j > hi) ? 'done' : 'inwin')), cap),
        window: { lo, hi },
        pointers: [{ i: lo, label: 'lo' }, { i: mid, label: 'mid', tone: 'violet' },
                   { i: hi, label: 'hi', tone: 'cyan' }],
        banner: { text: `a[mid] = ${a[mid]} ${goRight ? '>' : '<='} a[hi] = ${a[hi]}`, tone: 'active' },
        note: goRight
          ? 'mid is still in the first run, so the drop is to its right: <b>lo = mid + 1</b>.'
          : 'mid is already in the second run, so the minimum is at mid or left of it: <b>hi = mid</b>.',
      });
      if (goRight) lo = mid + 1; else hi = mid;
    }

    frames.push({
      row: row(a.map((v, j) => cell(v, j === lo ? 'hit' : 'done')), cap),
      pointers: [{ i: lo, label: 'min' }],
      banner: { text: `minimum = ${a[lo]} at index ${lo}`, tone: 'hit' },
      note: 'lo and hi met at the first element of the second run.',
    });
    return frames;
  }

  /* --------------------------------------------------------- linked list
     Chapter 6: in-place reversal (input.head = array) or Floyd's cycle detection
     (input.head = {vals, pos}). */
  function linkedList({ head }) {
    if (head && !Array.isArray(head)) return floyd(head.vals || [], head.pos ?? -1);
    return reverseList((head || []).slice(0, 12));
  }

  const chain = (vals) => vals.length ? vals.join(' → ') : '∅';

  function reverseList(a) {
    const frames = [];
    frames.push({
      row: row(a.map(v => cell(v, 'idle')), 'original chain'),
      pointers: a.length ? [{ i: 0, label: 'curr' }] : [],
      banner: { text: `reversed: ∅    remaining: ${chain(a)}`, tone: 'note' },
      note: 'Each node only knows its successor. Walk forward with prev = null and curr = head, '
          + 'turning one pointer around per step.',
    });
    for (let i = 0; i < a.length; i++) {
      const reversed = a.slice(0, i + 1).reverse();
      const remaining = a.slice(i + 1);
      frames.push({
        row: row(a.map((v, j) => cell(v, j === i ? 'active' : j < i ? 'hit' : 'idle')), 'original chain'),
        pointers: [
          ...(i + 1 < a.length ? [{ i: i + 1, label: 'next', tone: 'cyan' }] : []),
          { i, label: 'curr' },
        ],
        banner: { text: `reversed: ${chain(reversed)}    remaining: ${chain(remaining)}`, tone: 'inwin' },
        note: `Save next = <b>${remaining[0] ?? 'null'}</b>, point <b>${a[i]}</b>.next back at `
            + `<b>${i ? a[i - 1] : 'null'}</b>, then prev = ${a[i]}, curr = ${remaining[0] ?? 'null'}.`,
      });
    }
    frames.push({
      row: row([...a].reverse().map(v => cell(v, 'hit')), 'reversed chain'),
      pointers: a.length ? [{ i: 0, label: 'prev' }] : [],
      banner: { text: 'curr is null → return prev, the new head', tone: 'hit' },
      note: 'Return <b>prev</b>. The old head is now the tail, pointing at null. O(n) time, O(1) space.',
    });
    return frames;
  }

  function floyd(vals, pos) {
    const a = vals.slice(0, 12);
    const n = a.length;
    const nxt = (i) => (i === n - 1 ? (pos >= 0 && pos < n ? pos : -1) : i + 1);
    const frames = [];
    const cap = pos >= 0 ? `tail links back to index ${pos}` : 'no cycle';
    const paint = (s, f, met) => a.map((v, j) => cell(v,
      met && j === s ? 'hit' : j === s ? 'active' : j === f ? 'inwin' : j >= pos && pos >= 0 ? 'note' : 'idle'));

    if (n === 0) {
      return [{ row: row([], 'empty list'), banner: { text: 'head is null → no cycle', tone: 'miss' },
                note: 'An empty list cannot loop. Return <b>false</b>.' }];
    }
    let s = 0, f = 0;
    frames.push({
      row: row(paint(s, f, false), cap),
      pointers: n ? [{ i: 0, label: 'slow+fast' }] : [],
      note: 'Two runners from the head: slow moves one node per step, fast moves two. No '
          + 'memory of visited nodes is needed.',
    });
    for (let step = 1; step <= 3 * n + 2; step++) {
      if (f < 0 || nxt(f) < 0) {
        frames.push({
          row: row(paint(s, -1, false), cap),
          banner: { text: 'fast fell off the end → no cycle', tone: 'miss' },
          note: 'A list with an end cannot loop. Return <b>false</b>.',
        });
        return frames;
      }
      s = nxt(s);
      f = nxt(nxt(f));
      const met = s === f && f >= 0;
      frames.push({
        row: row(paint(s, f, met), cap),
        pointers: met ? [{ i: s, label: 'meet' }]
          : [{ i: s, label: 'slow' }, ...(f >= 0 ? [{ i: f, label: 'fast', tone: 'cyan' }] : [])],
        banner: met ? { text: `slow and fast meet at index ${s} → cycle`, tone: 'hit' } : null,
        note: met ? 'Inside a loop the gap closes by one node per step, so they cannot pass each '
                  + 'other without meeting. Return <b>true</b>.'
                  : `Step ${step}: slow at index ${s}, fast at ${f < 0 ? 'the end' : 'index ' + f}.`,
      });
      if (met) return frames;
      if (f < 0) {
        frames.push({
          row: row(paint(s, -1, false), cap),
          banner: { text: 'fast fell off the end → no cycle', tone: 'miss' },
          note: 'A list with an end cannot loop. Return <b>false</b>.',
        });
        return frames;
      }
    }
    return frames;
  }

  /* ------------------------------------------------------ tree traversal
     Chapter 7: BFS level by level (mode 'levels'), or the right-side view
     (mode 'right' — the last node of every level). input.root is LeetCode
     level-order with nulls. */
  function buildTree(level) {
    const vals = (level || []).slice(0, 31);
    if (!vals.length || vals[0] == null) return [];
    const nodes = [{ id: 0, val: vals[0], depth: 0, parent: null, left: null, right: null }];
    const queue = [nodes[0]];
    let i = 1;
    while (queue.length && i < vals.length) {
      const nd = queue.shift();
      for (const side of ['left', 'right']) {
        if (i < vals.length && vals[i] != null) {
          const child = { id: nodes.length, val: vals[i], depth: nd.depth + 1, parent: nd.id,
                          left: null, right: null };
          nd[side] = child.id;
          nodes.push(child);
          queue.push(child);
        }
        i++;
      }
    }
    // in-order rank gives each node its own column
    let rank = 0;
    const visit = (id) => {
      if (id == null) return;
      visit(nodes[id].left);
      nodes[id].order = rank++;
      visit(nodes[id].right);
    };
    visit(0);
    return nodes;
  }

  function treeTraversal({ root, mode }) {
    const nodes = buildTree(root);
    const right = mode === 'right';
    const title = right ? 'right side view' : 'levels so far';
    const frames = [];
    const paint = (state, caption) => ({
      caption,
      nodes: nodes.map(nd => ({ id: nd.id, val: nd.val, depth: nd.depth, order: nd.order,
                                parent: nd.parent, state: state(nd) })),
    });
    if (!nodes.length) {
      return [{ tree: paint(() => 'idle', 'tree'), banner: { text: 'root is null → []', tone: 'miss' },
                side: { title, entries: [] }, note: 'An empty tree has no levels. Return an empty list.' }];
    }

    const done = new Set();
    const out = [];
    let queue = [0];
    frames.push({
      tree: paint(nd => nd.id === 0 ? 'inwin' : 'idle', 'tree · queue in cyan'),
      side: { title, entries: [] },
      banner: { text: 'queue: [' + nodes[0].val + ']', tone: 'inwin' },
      note: 'Seed the queue with the root. At the start of every round the queue holds exactly '
          + 'one whole level — that is what makes the levels separable.',
    });

    let depth = 0;
    while (queue.length) {
      const size = queue.length;
      const level = [];
      const next = [];
      for (let k = 0; k < size; k++) {
        const id = queue[k];
        const nd = nodes[id];
        level.push(nd.val);
        for (const c of [nd.left, nd.right]) if (c != null) next.push(c);
        const isLast = k === size - 1;
        frames.push({
          tree: paint(x => x.id === id ? 'active'
                         : done.has(x.id) ? (right && out.some(o => o.id === x.id) ? 'hit' : 'done')
                         : queue.slice(k + 1).includes(x.id) || next.includes(x.id) ? 'inwin' : 'idle',
                      `tree · level ${depth} · size ${size}`),
          side: { title, entries: [...out.map(o => ({ k: right ? o.val : '[' + o.vals.join(',') + ']',
                                                      tone: 'done' })),
                                   ...(right ? [] : [{ k: '[' + level.join(',') + ']', tone: 'active' }])] },
          banner: right && isLast
            ? { text: `${nd.val} is the last of level ${depth} → visible from the right`, tone: 'hit' }
            : { text: `pop ${nd.val} (${k + 1} of ${size}) · enqueue its children left, then right`,
                tone: 'active' },
          note: right
            ? (isLast ? `Every other node on this level is hidden behind <b>${nd.val}</b>. `
                        + (nd.depth > 0 && nodes.filter(z => z.depth === nd.depth).length === 1
                           && nodes[nd.parent].left === nd.id
                           ? 'It hangs off a LEFT child — following right pointers alone would miss it.'
                           : 'Record it.')
                      : `<b>${nd.val}</b> is not last on its level, so something to its right hides it.`)
            : `Process exactly <b>${size}</b> node${size > 1 ? 's' : ''} this round — the size `
              + 'recorded before the loop — so children enqueued now wait for the next round.',
        });
        done.add(id);
        if (right && isLast) out.push({ id, val: nd.val });
      }
      if (!right) out.push({ vals: level });
      queue = next;
      depth++;
    }
    frames.push({
      tree: paint(x => right ? (out.some(o => o.id === x.id) ? 'hit' : 'done') : 'hit', 'tree'),
      side: { title, entries: out.map(o => ({ k: right ? o.val : '[' + o.vals.join(',') + ']', tone: 'hit' })) },
      banner: { text: 'queue empty → done', tone: 'hit' },
      note: right ? 'The answer is the last node of each level, top to bottom. O(n) time.'
                  : 'Every node entered and left the queue once: O(n) time, O(width) space.',
    });
    return frames;
  }

  /* ---------------------------------------------------------------- heap
     Chapter 8. Array-backed binary heap drawn as the complete tree it is.
     input.stones → Last Stone Weight (max-heap, smash the two heaviest);
     input.k/nums/adds → Kth Largest in a Stream (min-heap capped at k). */
  function heapTree(a, state, caption) {
    const n = a.length;
    let rank = 0;
    const order = new Array(n);
    const visit = (i) => {            // in-order over the implicit tree = column
      if (i >= n) return;
      visit(2 * i + 1);
      order[i] = rank++;
      visit(2 * i + 2);
    };
    visit(0);
    return {
      caption,
      nodes: a.map((v, i) => ({ id: i, val: v, depth: Math.floor(Math.log2(i + 1)),
                                order: order[i], parent: i ? (i - 1) >> 1 : null, state: state(i) })),
    };
  }

  function makeHeap(less) {
    const a = [];
    const swap = (i, j) => { const t = a[i]; a[i] = a[j]; a[j] = t; };
    return {
      a,
      push(v) {
        a.push(v);
        let i = a.length - 1;
        while (i && less(a[i], a[(i - 1) >> 1])) { swap(i, (i - 1) >> 1); i = (i - 1) >> 1; }
        return i;
      },
      pop() {
        const top = a[0], last = a.pop();
        if (a.length) {
          a[0] = last;
          let i = 0;
          for (;;) {
            const l = 2 * i + 1, r = l + 1;
            let m = i;
            if (l < a.length && less(a[l], a[m])) m = l;
            if (r < a.length && less(a[r], a[m])) m = r;
            if (m === i) break;
            swap(i, m);
            i = m;
          }
        }
        return top;
      },
    };
  }

  function heapPattern(input) {
    return input.stones ? stoneHeap(input.stones.slice(0, 12)) : kthStream(input);
  }

  function stoneHeap(stones) {
    const h = makeHeap((x, y) => x > y);
    const frames = [];
    const log = [];
    const frame = (state, banner, note, caption) => frames.push({
      tree: heapTree(h.a, state, caption || 'max-heap'),
      row: row(h.a.map((v, i) => cell(v, state(i))), 'heap array'),
      side: { title: 'collisions', entries: log.map(k => ({ k, tone: 'done' })) },
      banner, note,
    });
    stones.forEach(v => h.push(v));
    frame(i => (i === 0 ? 'active' : 'idle'), { text: `heapified ${stones.length} stones`, tone: 'note' },
          'Put every stone in a max-heap: the heaviest is always at the root, found in O(1) '
          + 'and removed in O(log n).');
    while (h.a.length > 1) {
      const y = h.pop(), x = h.pop();
      const d = y - x;
      let at = -1;
      if (d) at = h.push(d);
      log.push(d ? `${y} vs ${x} → ${d}` : `${y} vs ${x} → both gone`);
      frame(i => (i === at ? 'hit' : i === 0 ? 'active' : 'idle'),
            { text: d ? `smash ${y} and ${x} → push back ${d}` : `smash ${y} and ${x} → equal, both destroyed`,
              tone: d ? 'active' : 'miss' },
            `Pop the two heaviest, <b>${y}</b> and <b>${x}</b>. `
            + (d ? `The survivor weighs ${y} − ${x} = <b>${d}</b>; push it back and the heap re-sorts itself.`
                 : 'They are equal, so nothing goes back.'));
    }
    const ans = h.a.length ? h.a[0] : 0;
    frame(() => 'hit', { text: `${h.a.length ? 'one stone left' : 'no stones left'} → ${ans}`, tone: 'hit' },
          `Return <b>${ans}</b>. Each collision is O(log n), so the whole simulation is O(n log n).`);
    return frames;
  }

  function kthStream({ k, nums, adds }) {
    const h = makeHeap((x, y) => x < y);
    const frames = [];
    const answers = [];
    const frame = (state, banner, note) => frames.push({
      tree: heapTree(h.a, state, `min-heap · capped at k = ${k}`),
      row: row(h.a.map((v, i) => cell(v, state(i))), 'heap array'),
      side: { title: 'add() returns', entries: answers.map(v => ({ k: v, tone: 'done' })) },
      banner, note,
    });
    (nums || []).forEach(v => { h.push(v); if (h.a.length > k) h.pop(); });
    frame(i => (i === 0 ? 'hit' : 'idle'),
          { text: `keep only the ${k} largest seen so far`, tone: 'note' },
          `Load the initial values, dropping the smallest whenever the heap grows past <b>${k}</b>. `
          + 'What remains is the top k — and its minimum, the root, is the kth largest.');
    for (const v of (adds || []).slice(0, 8)) {
      const at = h.push(v);
      const evicted = h.a.length > k ? h.pop() : null;
      answers.push(h.a[0]);
      frame(i => (i === 0 ? 'hit' : evicted === null && i === at ? 'active' : 'idle'),
            { text: evicted === null ? `add(${v}) → ${h.a[0]}` : `add(${v}) · evict ${evicted} → ${h.a[0]}`,
              tone: evicted === v ? 'miss' : 'active' },
            evicted === v
              ? `<b>${v}</b> is smaller than everything in the top ${k}, so it is evicted at once. `
                + `The answer stays <b>${h.a[0]}</b>.`
              : `Push <b>${v}</b>${evicted === null ? '' : `, then pop the smallest (<b>${evicted}</b>) to keep `
                + `exactly ${k}`}. The root, <b>${h.a[0]}</b>, is the kth largest. O(log k) per add.`);
    }
    return frames;
  }

  /* ------------------------------------------------ backtracking search tree
     Every Chapter 9 mission. The whole search runs first, so each node keeps
     one position from the first frame to the last; a frame then shows the part
     of the tree the search has reached. Word Search and N-Queens search a
     board instead, so they draw the board. */
  function backtrackTree(input) {
    if (input.mode === 'word') return wordSearchViz(input);
    if (input.mode === 'queens') return queensViz(input);
    const M = BT_MODES[input.mode];
    if (!M) return [{ note: `unknown backtracking mode ${input.mode}` }];

    const nodes = [];
    const events = [];
    const add = (val, parent, depth, state) => {
      const nd = { id: nodes.length, val, parent, depth, kids: [], state };
      nodes.push(nd);
      if (parent != null) nodes[parent].kids.push(nd.id);
      return nd.id;
    };
    const found = [];
    const go = (st, id, depth) => {
      const answer = M.answer(st);
      events.push({ type: 'enter', id, path: M.path(st) });
      if (answer) {
        found.push(M.show(st));
        events.push({ type: 'record', id, path: M.path(st), result: found.length - 1 });
        if (M.stopAtAnswer !== false) return;
      }
      for (const ch of M.choices(st)) {
        const cid = add(ch.label, id, depth + 1, ch.next ? null : 'miss');
        if (!ch.next) {
          events.push({ type: 'prune', id: cid, parent: id, path: M.path(st), why: ch.why });
          continue;
        }
        go(ch.next, cid, depth + 1);
        events.push({ type: 'undo', id, path: M.path(st), label: ch.label });
      }
    };
    go(M.start(input), add(M.rootLabel || '·', null, 0, null), 0);

    // Leaves take consecutive slots; a parent sits midway over its children.
    let slot = 0;
    const place = id => {
      const nd = nodes[id];
      if (!nd.kids.length) { nd.x = slot++; return; }
      nd.kids.forEach(place);
      nd.x = (nodes[nd.kids[0]].x + nodes[nd.kids[nd.kids.length - 1]].x) / 2;
    };
    place(0);

    const seen = new Set();
    const hits = new Set();
    const frames = [{
      tree: { caption: 'search tree', slots: slot, nodes: [] },
      side: { title: M.sideTitle || 'found', entries: [] },
      banner: { text: M.title, tone: 'note' },
      note: M.intro,
    }];
    const pathIds = id => {
      const out = new Set();
      for (let c = id; c != null; c = nodes[c].parent) out.add(c);
      return out;
    };
    let shown = 0;
    for (const ev of events) {
      if (ev.type === 'undo') continue;
      seen.add(ev.id);
      if (ev.type === 'record') hits.add(ev.id);
      if (ev.type === 'record') shown = ev.result + 1;
      const cur = ev.type === 'prune' ? ev.parent : ev.id;
      const onPath = pathIds(cur);
      frames.push({
        tree: {
          caption: 'search tree', slots: slot,
          nodes: nodes.filter(nd => seen.has(nd.id)).map(nd => ({
            id: nd.id, val: nd.val, depth: nd.depth, order: nd.x, parent: nd.parent,
            // The live path outranks "recorded": in Subsets every node is an
            // answer, and green everywhere would hide where the search is.
            state: nd.state === 'miss' ? 'miss'
              : nd.id === cur ? (hits.has(nd.id) ? 'hit' : 'active')
              : onPath.has(nd.id) ? 'inwin'
              : hits.has(nd.id) ? 'hit' : 'idle',
          })),
        },
        row: row(ev.path.length ? ev.path.map(v => cell(v, 'inwin')) : [cell('—', 'idle')], M.pathCaption || 'path'),
        side: {
          title: `${M.sideTitle || 'found'} · ${shown}`,
          entries: found.slice(0, shown).map((k, i) => ({ k, tone: ev.type === 'record' && i === ev.result ? 'hit' : 'idle' })),
        },
        banner: ev.type === 'record' ? { text: `record ${found[ev.result]}`, tone: 'hit' }
          : ev.type === 'prune' ? { text: `cut ${nodes[ev.id].val}: ${ev.why}`, tone: 'miss' }
          : { text: ev.id === 0 ? 'start with nothing chosen' : `choose ${nodes[ev.id].val}`, tone: 'active' },
        note: ev.type === 'record' ? M.recordNote(found[ev.result])
          : ev.type === 'prune' ? `<b>${nodes[ev.id].val}</b> is cut before it is explored: ${ev.why}. `
            + 'Nothing below it is ever generated — that is the whole saving of backtracking.'
          : ev.id === 0 ? M.intro
          : M.enterNote(ev.path),
      });
    }
    frames.push({
      tree: frames[frames.length - 1].tree,
      side: { title: `${M.sideTitle || 'found'} · ${found.length}`, entries: found.map(k => ({ k, tone: 'hit' })) },
      banner: { text: `search complete — ${found.length} found`, tone: 'note' },
      note: M.outro(found.length),
    });
    return frames;
  }

  const fmtList = a => `[${a.join(',')}]`;
  const sortedNums = a => a.slice().sort((x, y) => x - y);

  const BT_MODES = {
    subsets: {
      title: 'every node is a subset',
      intro: 'Each step picks one more element from the ones to the <b>right</b> of the last pick, '
        + 'so every set is built in exactly one order and none repeats. Every node — the root included — is a subset.',
      start: ({ nums }) => ({ a: nums.slice(0, 5), i: 0, path: [] }),
      answer: () => true, stopAtAnswer: false,
      path: st => st.path, show: st => fmtList(st.path),
      choices: st => st.a.slice(st.i).map((v, k) => ({ label: v, next: { a: st.a, i: st.i + k + 1, path: [...st.path, v] } })),
      enterNote: p => `Path is now ${fmtList(p)}. Only elements after <b>${p[p.length - 1]}</b> may be added next.`,
      recordNote: r => `${r} is a subset — record a <b>copy</b> of the path, because the path itself keeps changing.`,
      outro: n => `${n} subsets = 2<sup>n</sup>. O(n · 2<sup>n</sup>) time: 2<sup>n</sup> nodes, and copying each costs up to n.`,
    },
    subsets2: {
      title: 'sorted, duplicate siblings skipped',
      intro: 'Sort first so equal values sit together. At any one level, a value equal to the sibling just tried '
        + 'would rebuild the same subsets, so it is skipped — but going <b>deeper</b> with an equal value is fine.',
      start: ({ nums }) => ({ a: sortedNums(nums).slice(0, 6), i: 0, path: [] }),
      answer: () => true, stopAtAnswer: false,
      path: st => st.path, show: st => fmtList(st.path),
      choices: st => st.a.slice(st.i).map((v, k) => {
        const j = st.i + k;
        return j > st.i && st.a[j] === st.a[j - 1]
          ? { label: v, why: `same value as the sibling before it` }
          : { label: v, next: { a: st.a, i: j + 1, path: [...st.path, v] } };
      }),
      enterNote: p => `Path ${fmtList(p)}. The skip rule compares with the previous <i>sibling</i> (j > start), not the previous index.`,
      recordNote: r => `${r} recorded. It cannot appear twice: its only possible build order is the one taken.`,
      outro: n => `${n} distinct subsets. Using j > 0 instead of j > start would also cut [2,2]-style subsets.`,
    },
    combo: {
      title: 'reuse allowed, sorted, stop past the target',
      intro: 'Candidates are sorted. A pick may reuse the same candidate (the next level starts at the same index), '
        + 'but never an earlier one — that is what stops [2,3] and [3,2] both appearing. Once a candidate overshoots, every larger one does too.',
      start: ({ nums, target }) => ({ a: sortedNums(nums), i: 0, rem: target, path: [] }),
      answer: st => st.rem === 0,
      path: st => st.path, show: st => fmtList(st.path), sideTitle: 'combinations',
      choices: st => {
        const out = [];
        for (let j = st.i; j < st.a.length; j++) {
          if (st.a[j] > st.rem) { out.push({ label: st.a[j], why: `${st.a[j]} > ${st.rem} remaining, and so is everything after it` }); break; }
          out.push({ label: st.a[j], next: { a: st.a, i: j, rem: st.rem - st.a[j], path: [...st.path, st.a[j]] } });
        }
        return out;
      },
      enterNote: p => `Path ${fmtList(p)}, sum ${p.reduce((s, v) => s + v, 0)}. The next pick starts at the same candidate — it may be reused.`,
      recordNote: r => `${r} hits the target exactly. Record a copy and back up.`,
      outro: n => `${n} combinations. Sorting is what makes the early <b>break</b> correct.`,
    },
    combo2: {
      title: 'each charge once, duplicates skipped',
      intro: 'Sorted, each element used at most once (the next level starts one index later). '
        + 'Equal values side by side would produce the same combination twice, so a repeat <b>sibling</b> is skipped.',
      start: ({ nums, target }) => ({ a: sortedNums(nums), i: 0, rem: target, path: [] }),
      answer: st => st.rem === 0,
      path: st => st.path, show: st => fmtList(st.path), sideTitle: 'combinations',
      choices: st => {
        const out = [];
        for (let j = st.i; j < st.a.length; j++) {
          if (j > st.i && st.a[j] === st.a[j - 1]) { out.push({ label: st.a[j], why: 'same value as the sibling before it' }); continue; }
          if (st.a[j] > st.rem) { out.push({ label: st.a[j], why: `${st.a[j]} > ${st.rem} remaining` }); break; }
          out.push({ label: st.a[j], next: { a: st.a, i: j + 1, rem: st.rem - st.a[j], path: [...st.path, st.a[j]] } });
        }
        return out;
      },
      enterNote: p => `Path ${fmtList(p)}, sum ${p.reduce((s, v) => s + v, 0)}.`,
      recordNote: r => `${r} sums to the target. Its duplicate twin was never generated, so no set is needed to dedupe.`,
      outro: n => `${n} unique combinations, found without ever building a duplicate.`,
    },
    perm: {
      title: 'any unused element may come next',
      intro: 'Order matters now, so every level may pick <b>any</b> element not already on the path. '
        + 'A boolean used[] array (or swapping in place) tracks what is taken.',
      start: ({ nums }) => ({ a: nums.slice(0, 4), path: [] }),
      answer: st => st.path.length === st.a.length,
      path: st => st.path, show: st => fmtList(st.path), sideTitle: 'permutations',
      choices: st => st.a.filter(v => !st.path.includes(v)).map(v => ({ label: v, next: { a: st.a, path: [...st.path, v] } })),
      enterNote: p => `Path ${fmtList(p)}. Mark it used, recurse, then unmark it on the way back up.`,
      recordNote: r => `${r} uses every element — a full permutation.`,
      outro: n => `${n} permutations = n!. O(n · n!) time.`,
    },
    parens: {
      title: 'open while you can, close while you may',
      intro: 'Build the string one character at a time. An "(" is allowed while fewer than n are open; '
        + 'a ")" only while it has an unmatched "(" to close. No invalid prefix is ever built.',
      rootLabel: '·',
      start: ({ n }) => ({ n: Math.min(n, 3), open: 0, close: 0, s: '' }),
      answer: st => st.s.length === 2 * st.n,
      path: st => st.s.split(''), show: st => st.s, sideTitle: 'strings', pathCaption: 'prefix',
      choices: st => {
        const out = [];
        if (st.open < st.n) out.push({ label: '(', next: { ...st, open: st.open + 1, s: st.s + '(' } });
        if (st.close < st.open) out.push({ label: ')', next: { ...st, close: st.close + 1, s: st.s + ')' } });
        return out;
      },
      enterNote: p => {
        const o = p.filter(c => c === '(').length, c = p.length - o;
        return `Prefix "${p.join('')}": ${o} open, ${c} closed. ${o === c ? 'Nothing to close, so only "(" is legal.' : ''}`;
      },
      recordNote: r => `"${r}" is complete and balanced by construction.`,
      outro: n => `${n} strings — the nth Catalan number.`,
    },
    partition: {
      title: 'cut a palindrome off the front, recurse on the rest',
      intro: 'At each level, try every prefix of what remains. Only a palindromic prefix may be cut; '
        + 'when nothing remains, the pieces on the path are one partition.',
      start: ({ s }) => ({ s: s.slice(0, 6), i: 0, path: [] }),
      answer: st => st.i === st.s.length,
      path: st => st.path, show: st => fmtList(st.path.map(p => `"${p}"`)), sideTitle: 'partitions', pathCaption: 'pieces',
      choices: st => {
        const out = [];
        for (let j = st.i + 1; j <= st.s.length; j++) {
          const piece = st.s.slice(st.i, j);
          out.push(piece === piece.split('').reverse().join('')
            ? { label: piece, next: { s: st.s, i: j, path: [...st.path, piece] } }
            : { label: piece, why: `"${piece}" is not a palindrome` });
        }
        return out;
      },
      enterNote: p => `Pieces so far: ${p.map(x => `"${x}"`).join(' ')}.`,
      recordNote: r => `The whole string is used up: ${r} is a partition.`,
      outro: n => `${n} partitions. O(n · 2<sup>n</sup>) worst case — "aaaa…" makes every cut legal.`,
    },
    letters: {
      title: 'one letter per digit',
      intro: 'Depth i picks a letter for digit i. The tree has one level per digit and branches 3 or 4 ways.',
      start: ({ digits }) => ({ d: digits.slice(0, 3), i: 0, s: '' }),
      answer: st => st.d.length > 0 && st.i === st.d.length,
      path: st => st.s.split(''), show: st => st.s, sideTitle: 'combinations', pathCaption: 'letters',
      choices: st => st.i >= st.d.length ? [] : PHONE[st.d[st.i]].split('').map(c => ({ label: c, next: { ...st, i: st.i + 1, s: st.s + c } })),
      enterNote: p => `"${p.join('')}" — next digit gets its letters.`,
      recordNote: r => `"${r}" has a letter for every digit.`,
      outro: n => `${n} combinations. Empty input returns an empty list, not [""] — there is no combination of nothing.`,
    },
  };
  const PHONE = { 2: 'abc', 3: 'def', 4: 'ghi', 5: 'jkl', 6: 'mno', 7: 'pqrs', 8: 'tuv', 9: 'wxyz' };

  function wordSearchViz({ board, word }) {
    const R = board.length, C = board[0].length;
    const frames = [];
    const path = [];
    let found = false;
    const snap = (cur, curState, banner, note) => {
      const on = new Set(path.map(([r, c]) => r * C + c));
      frames.push({
        grid: {
          caption: 'board',
          cells: board.map((rw, r) => rw.map((ch, c) => cell(ch,
            cur && cur[0] === r && cur[1] === c ? curState : on.has(r * C + c) ? 'inwin' : 'idle'))),
        },
        row: row(word.split('').map((ch, i) => cell(ch, i < path.length ? 'hit' : 'idle')), 'word'),
        banner, note,
      });
    };
    snap(null, null, { text: `find "${word}"`, tone: 'note' },
         'Try every cell as a start. From a matching cell, step to a neighbour that matches the next letter, '
         + 'marking cells on the path so none is used twice. A dead end unmarks the cell and backs up.');
    const dfs = (r, c, i) => {
      if (frames.length > 70) return false;
      if (r < 0 || c < 0 || r >= R || c >= C) return false;
      if (path.some(([pr, pc]) => pr === r && pc === c)) {
        snap([r, c], 'miss', { text: `(${r},${c}) is already on the path`, tone: 'miss' },
             'A cell may be used once per path. Marking it (e.g. overwrite with \'#\') makes this an O(1) check.');
        return false;
      }
      if (board[r][c] !== word[i]) {
        snap([r, c], 'miss', { text: `(${r},${c}) is ${board[r][c]}, need ${word[i]}`, tone: 'miss' },
             `Wrong letter — this branch is abandoned immediately.`);
        return false;
      }
      path.push([r, c]);
      snap([r, c], i === word.length - 1 ? 'hit' : 'active',
           { text: `${board[r][c]} at (${r},${c}) matches letter ${i}`, tone: 'active' },
           i === word.length - 1 ? 'Every letter matched along one path.' : `Matched ${i + 1} of ${word.length}. Look at the four neighbours for "${word[i + 1]}".`);
      if (i === word.length - 1) return true;
      for (const [dr, dc] of [[-1, 0], [0, 1], [1, 0], [0, -1]]) {
        if (dfs(r + dr, c + dc, i + 1)) return true;
      }
      path.pop();
      snap([r, c], 'miss', { text: `dead end at (${r},${c}) — unmark and back up`, tone: 'miss' },
           'No neighbour continued the word. Unmark this cell so other paths may use it.');
      return false;
    };
    outer: for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      if (board[r][c] !== word[0]) continue;
      if (dfs(r, c, 0)) { found = true; break outer; }
    }
    snap(null, null, { text: found ? `"${word}" found → true` : `"${word}" not found → false`, tone: found ? 'hit' : 'miss' },
         'O(m · n · 3<sup>L</sup>): each start cell, then at most 3 new directions per letter (one is where we came from).');
    return frames;
  }

  function queensViz({ n }) {
    n = Math.min(n, 5);
    const cols = [];
    const frames = [];
    const sols = [];
    const attacked = (r, c) => cols.some((qc, qr) => qc === c || qr - qc === r - c || qr + qc === r + c);
    const snap = (cur, state, banner, note) => frames.push({
      grid: {
        caption: `${n} × ${n} board`,
        cells: Array.from({ length: n }, (_, r) => Array.from({ length: n }, (_, c) =>
          cur && cur[0] === r && cur[1] === c ? cell(state === 'miss' ? '×' : 'Q', state)
          : cols[r] === c ? cell('Q', 'hit')
          : r >= cols.length && attacked(r, c) ? cell('·', 'done') : cell('', 'idle'))),
      },
      row: row(Array.from({ length: n }, (_, r) => cell(r < cols.length ? cols[r] : '–', r < cols.length ? 'hit' : 'idle')), 'queen column per row'),
      side: { title: `boards · ${sols.length}`, entries: sols.map(s => ({ k: fmtList(s), tone: 'idle' })) },
      banner, note,
    });
    snap(null, null, { text: 'one queen per row', tone: 'note' },
         'Place queens row by row. A column, a "\\" diagonal (r − c) and a "/" diagonal (r + c) can each hold one queen, '
         + 'so three sets answer "is this square attacked?" in O(1).');
    const go = r => {
      if (frames.length > 90) return;
      if (r === n) {
        sols.push(cols.slice());
        snap(null, null, { text: `board ${sols.length} complete`, tone: 'hit' },
             `All ${n} rows hold a queen and none attack each other. Record the board, then keep searching.`);
        return;
      }
      for (let c = 0; c < n; c++) {
        if (attacked(r, c)) {
          snap([r, c], 'miss', { text: `(${r},${c}) is attacked`, tone: 'miss' },
               'Attacked by a queen above — this square is never explored. Everything below it is pruned with it.');
          continue;
        }
        cols.push(c);
        snap([r, c], 'active', { text: `queen at (${r},${c})`, tone: 'active' },
             `Row ${r}, column ${c} is safe. Add it to the three sets and move to row ${r + 1}.`);
        go(r + 1);
        cols.pop();
      }
    };
    go(0);
    snap(null, null, { text: `${sols.length} boards`, tone: 'note' },
         `${n} queens: ${sols.length} solution(s). Checking whole boards would test n<sup>n</sup> placements; pruning visits a tiny fraction.`);
    return frames;
  }

  /* ------------------------------------------------------------------ trie
     Implement Trie, Add and Search Words, Word Search II. The finished trie
     is laid out once — leaves take consecutive slots, parents centre over
     their children — so a node never moves; each frame shows the nodes that
     exist so far. Violet marks a node where a word ends. */
  function buildTrie(words) {
    const nodes = [{ id: 0, ch: '·', parent: null, depth: 0, kids: new Map() }];
    for (const w of words) {
      let cur = 0;
      for (const ch of w) {
        if (!nodes[cur].kids.has(ch)) {
          nodes.push({ id: nodes.length, ch, parent: cur, depth: nodes[cur].depth + 1, kids: new Map() });
          nodes[cur].kids.set(ch, nodes.length - 1);
        }
        cur = nodes[cur].kids.get(ch);
      }
    }
    let slot = 0;
    const place = id => {
      const nd = nodes[id];
      const kids = [...nd.kids.keys()].sort().map(k => nd.kids.get(k));
      if (!kids.length) { nd.x = slot++; return; }
      kids.forEach(place);
      nd.x = (nodes[kids[0]].x + nodes[kids[kids.length - 1]].x) / 2;
    };
    place(0);
    return { nodes, slots: Math.max(1, slot) };
  }

  function trieTree(T, exists, stateOf, caption) {
    return {
      caption: caption || 'trie', slots: T.slots,
      nodes: T.nodes.filter(n => exists.has(n.id)).map(n => ({
        id: n.id, val: n.ch, depth: n.depth, order: n.x, parent: n.parent, state: stateOf(n),
      })),
    };
  }

  function triePattern(input) {
    if (input.mode === 'wild') return trieWildViz(input);
    if (input.mode === 'board') return trieBoardViz(input);
    return trieOpsViz(input);
  }

  function trieOpsViz({ ops, args }) {
    const T = buildTrie(ops.map((op, i) => (op === 'insert' ? args[i][0] : '')).filter(Boolean));
    const exists = new Set([0]);
    const ends = new Set();
    const log = [];
    const frames = [];
    const push = (word, at, path, cur, curState, banner, note) => frames.push({
      tree: trieTree(T, exists, n => n.id === cur ? curState
        : path.has(n.id) ? 'inwin' : ends.has(n.id) ? 'note' : 'idle'),
      row: row(word.split('').map((c, i) => cell(c, i < at ? 'hit' : i === at ? 'active' : 'idle')), 'word'),
      side: { title: 'calls', entries: log.map((k, i) => ({
        k, tone: i !== log.length - 1 ? 'idle' : k.endsWith('false') ? 'miss' : 'hit' })) },
      banner, note,
    });
    frames.push({
      tree: trieTree(T, exists, () => 'idle'),
      side: { title: 'calls', entries: [] },
      banner: { text: 'empty trie: just the root', tone: 'note' },
      note: 'Every edge is one letter; the path from the root spells a prefix. A node where an inserted word '
        + 'ends is marked (violet here) — that flag is the only difference between a word and a prefix.',
    });
    ops.forEach((op, k) => {
      if (op !== 'insert' && op !== 'search' && op !== 'startsWith') return;
      const w = args[k][0];
      const path = new Set([0]);
      let cur = 0;
      for (let i = 0; i < w.length; i++) {
        const nxt = T.nodes[cur].kids.get(w[i]);
        if (op === 'insert') {
          const fresh = !exists.has(nxt);
          exists.add(nxt);
          path.add(nxt);
          cur = nxt;
          push(w, i, path, cur, fresh ? 'hit' : 'active',
               { text: `insert "${w}": ${fresh ? 'create' : 'follow'} '${w[i]}'`, tone: fresh ? 'hit' : 'active' },
               fresh ? `No child '${w[i]}' yet, so create it. Shared beginnings are stored once — only new letters cost space.`
                     : `'${w[i]}' already exists — some earlier word shares this prefix. Just walk down.`);
          continue;
        }
        if (nxt == null || !exists.has(nxt)) {
          log.push(`${op}("${w}") → false`);
          push(w, i, path, cur, 'miss', { text: `${op}("${w}"): no child '${w[i]}' → false`, tone: 'miss' },
               `The walk falls off the trie at '${w[i]}': no stored word continues this way. O(L) — the size of the trie never mattered.`);
          return;
        }
        path.add(nxt);
        cur = nxt;
        push(w, i, path, cur, 'active', { text: `${op}("${w}"): follow '${w[i]}'`, tone: 'active' },
             `Follow the edge for '${w[i]}'.`);
      }
      if (op === 'insert') {
        ends.add(cur);
        log.push(`insert("${w}")`);
        push(w, w.length, path, cur, 'note', { text: `mark "${w}" as a word`, tone: 'note' },
             `The last node of "${w}" gets the end-of-word flag.`);
      } else if (op === 'startsWith') {
        log.push(`startsWith("${w}") → true`);
        push(w, w.length, path, cur, 'hit', { text: `startsWith("${w}") → true`, tone: 'hit' },
             'The whole prefix is a path in the trie, so some inserted word starts with it. No flag needed.');
      } else {
        const ok = ends.has(cur);
        log.push(`search("${w}") → ${ok}`);
        push(w, w.length, path, cur, ok ? 'hit' : 'miss',
             { text: `search("${w}") → ${ok}`, tone: ok ? 'hit' : 'miss' },
             ok ? `The walk ends on a node flagged as a word.`
                : `The path exists, but its last node is not flagged: "${w}" is only a prefix of something inserted.`);
      }
    });
    return frames;
  }

  function trieWildViz({ words, queries }) {
    const T = buildTrie(words);
    const exists = new Set(T.nodes.map(n => n.id));
    const ends = new Set();
    for (const w of words) {
      let cur = 0;
      for (const ch of w) cur = T.nodes[cur].kids.get(ch);
      ends.add(cur);
    }
    const frames = [{
      tree: trieTree(T, exists, n => (ends.has(n.id) ? 'note' : 'idle')),
      side: { title: 'searches', entries: [] },
      banner: { text: `added ${words.map(w => `"${w}"`).join(', ')}`, tone: 'note' },
      note: 'addWord is an ordinary trie insert. The new part is search: a letter follows one edge, but a dot '
        + 'may match any letter, so it must try every child.',
    }];
    const log = [];
    for (const q of queries) {
      const dead = new Set();
      const path = [0];
      const snap = (cur, state, banner, note, at) => frames.push({
        tree: trieTree(T, exists, n => n.id === cur ? state : path.includes(n.id) ? 'inwin'
          : dead.has(n.id) ? 'miss' : ends.has(n.id) ? 'note' : 'idle'),
        row: row(q.split('').map((c, i) => cell(c, i < at ? 'hit' : i === at ? 'active' : 'idle')), 'pattern'),
        side: { title: 'searches', entries: log.map(k => ({ k, tone: 'idle' })) },
        banner, note,
      });
      const match = (i, id) => {
        if (frames.length > 70) return false;
        if (i === q.length) {
          const ok = ends.has(id);
          if (!ok) dead.add(id);
          snap(id, ok ? 'hit' : 'miss', { text: ok ? 'pattern used up on a word node' : 'used up, but not on a word', tone: ok ? 'hit' : 'miss' },
               ok ? 'Every position matched and the node is flagged as a word.' : 'All letters matched, but no word ends here. Back up.', i);
          return ok;
        }
        const kids = q[i] === '.' ? [...T.nodes[id].kids.keys()].sort() : [q[i]];
        for (const ch of kids) {
          const nxt = T.nodes[id].kids.get(ch);
          if (nxt == null) {
            snap(id, 'miss', { text: `no child '${ch}'`, tone: 'miss' }, `Nothing stored continues with '${ch}' here.`, i);
            continue;
          }
          path.push(nxt);
          snap(nxt, 'active', { text: q[i] === '.' ? `'.' tries '${ch}'` : `follow '${ch}'`, tone: 'active' },
               q[i] === '.' ? `The dot branches: try child '${ch}', and if that fails, the next child.` : `Letter '${ch}' follows exactly one edge.`, i);
          if (match(i + 1, nxt)) return true;
          path.pop();
          dead.add(nxt);
        }
        return false;
      };
      const ok = match(0, 0);
      log.push(`search("${q}") → ${ok}`);
      frames.push({
        tree: trieTree(T, exists, n => (ends.has(n.id) ? 'note' : 'idle')),
        side: { title: 'searches', entries: log.map((k, i) => ({ k, tone: i === log.length - 1 ? (ok ? 'hit' : 'miss') : 'idle' })) },
        banner: { text: `search("${q}") → ${ok}`, tone: ok ? 'hit' : 'miss' },
        note: ok ? 'Found — the search stops at the first full match.' : 'Every branch failed, so no added word fits.',
      });
    }
    return frames;
  }

  function trieBoardViz({ board, words }) {
    const T = buildTrie(words);
    const exists = new Set(T.nodes.map(n => n.id));
    const wordAt = new Map();
    words.forEach(w => {
      let cur = 0;
      for (const ch of w) cur = T.nodes[cur].kids.get(ch);
      wordAt.set(cur, w);
    });
    const R = board.length, C = board[0].length;
    const found = [];
    const cells = [];         // board path
    const tpath = [0];        // trie path
    const frames = [];
    const snap = (banner, note, curState) => {
      const on = new Set(cells.map(([r, c]) => r * C + c));
      const last = cells[cells.length - 1];
      const cur = tpath[tpath.length - 1];
      frames.push({
        tree: trieTree(T, exists, n => n.id === cur && cur !== 0 ? curState
          : tpath.includes(n.id) && n.id !== 0 ? 'inwin' : wordAt.has(n.id) ? 'note' : 'idle'),
        grid: {
          caption: 'board',
          cells: board.map((rw, r) => rw.map((ch, c) => cell(ch,
            last && last[0] === r && last[1] === c ? curState : on.has(r * C + c) ? 'inwin' : 'idle'))),
        },
        row: row(cells.length ? cells.map(([r, c]) => cell(board[r][c], 'inwin')) : [cell('—', 'idle')], 'spelled so far'),
        side: { title: `found · ${found.length}`, entries: found.map(k => ({ k, tone: 'hit' })) },
        banner, note,
      });
    };
    snap({ text: `${words.length} words in one trie`, tone: 'note' },
         'Every word goes into one trie first. Then one DFS from each cell walks the board and the trie together: '
         + 'a step is allowed only if the trie has a child for that letter, so every word sharing the prefix is searched at once.', 'idle');
    const dfs = (r, c) => {
      if (frames.length > 80) return;
      const node = tpath[tpath.length - 1];
      cells.push([r, c]);
      const w = wordAt.get(node);
      if (w) {
        found.push(w);
        wordAt.delete(node);
        snap({ text: `"${w}" found`, tone: 'hit' },
             `This trie node ends a word. Record "${w}" and clear it, so another path to the same word is not reported twice.`, 'hit');
      } else {
        snap({ text: `step to '${board[r][c]}' at (${r},${c})`, tone: 'active' },
             'The trie still has a child for this letter, so some word could continue here.', 'active');
      }
      const saved = board[r][c];
      for (const [nr, nc] of [[r + 1, c], [r - 1, c], [r, c + 1], [r, c - 1]]) {
        if (nr < 0 || nc < 0 || nr >= R || nc >= C) continue;
        if (cells.some(([pr, pc]) => pr === nr && pc === nc)) continue;
        const nxt = T.nodes[node].kids.get(board[nr][nc]);
        if (nxt == null) continue;
        tpath.push(nxt);
        dfs(nr, nc);
        tpath.pop();
      }
      cells.pop();
      void saved;
    };
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      const first = T.nodes[0].kids.get(board[r][c]);
      if (first == null) continue;
      tpath.push(first);
      dfs(r, c);
      tpath.pop();
    }
    snap({ text: `done — ${found.length} of ${words.length} words on the board`, tone: 'note' },
         'Cells whose letter starts no word were never searched at all. A per-word search would have re-walked shared prefixes once per word.', 'idle');
    return frames;
  }

  /* ============================================================ graphs (Ch11)
     Grid floods — islands, multi-source BFS, floods from the border — and
     node-link graphs: clone, topological order, union-find, word ladder. */

  const GDIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const BIG = 2147483647;
  const inGrid = (g, r, c) => r >= 0 && c >= 0 && r < g.length && c < g[0].length;

  function graphBfs(input) {
    switch (input.mode) {
      case 'islands': case 'area': return floodIslands(input);
      case 'gates': case 'rot': return multiSource(input);
      case 'oceans': return oceansViz(input);
      case 'capture': return captureViz(input);
      case 'clone': return cloneViz(input);
      case 'topo': return topoViz(input);
      case 'union': return unionViz(input);
      case 'ladder': return ladderViz(input);
      default: return [];
    }
  }

  /* Number of Islands / Max Area of Island: scan, and flood each new island. */
  function floodIslands({ mode, grid }) {
    const area = mode === 'area';
    const land = v => v === '1' || v === 1;
    const R = grid.length, C = grid[0].length;
    const owner = grid.map(rw => rw.map(() => -1));
    const sizes = [];
    let best = -1, cur = null;
    const frames = [];
    const snap = (banner, note) => frames.push({
      grid: {
        caption: area ? 'grid · cell = island number once flooded' : 'grid · cell = island number once sunk',
        cells: grid.map((rw, r) => rw.map((v, c) => {
          if (!land(v)) return cell('·', 'done');
          const o = owner[r][c];
          if (cur && cur[0] === r && cur[1] === c) return cell(o + 1, 'active');
          if (o === -1) return cell('1', 'idle');
          if (o === sizes.length - 1 && cur) return cell(o + 1, 'inwin');
          return cell(o + 1, area && o === best ? 'note' : 'hit');
        })),
      },
      side: { title: area ? 'island → area' : `islands · ${sizes.length}`,
              entries: sizes.map((n, i) => ({ k: `#${i + 1}`, v: `${n} cell${n === 1 ? '' : 's'}`,
                                              tone: area && i === best ? 'note' : 'idle' })) },
      banner, note,
    });
    snap({ text: 'scan row by row', tone: 'note' },
         'Walk every cell. A land cell nobody has claimed yet is the first cell of a <b>new</b> island; '
         + 'flood it at once so none of its other cells is ever counted again.');
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      if (!land(grid[r][c]) || owner[r][c] !== -1) continue;
      const k = sizes.length;
      sizes.push(0);
      const q = [[r, c]];
      owner[r][c] = k;
      cur = [r, c];
      snap({ text: `new island #${k + 1} at (${r},${c})`, tone: 'active' },
           `Unclaimed land at (${r},${c}): count it, then flood outward — up, down, left, right, never diagonally.`);
      while (q.length) {
        const [cr, cc] = q.shift();
        sizes[k]++;
        cur = [cr, cc];
        if (sizes[k] > 1) {
          snap({ text: `island #${k + 1}: ${sizes[k]} cell${sizes[k] === 1 ? '' : 's'}`, tone: 'inwin' },
               `(${cr},${cc}) touches the island along an edge, so it is the same island. Mark it so the scan skips it later.`);
        }
        for (const [dr, dc] of GDIRS) {
          const nr = cr + dr, nc = cc + dc;
          if (inGrid(grid, nr, nc) && land(grid[nr][nc]) && owner[nr][nc] === -1) {
            owner[nr][nc] = k;
            q.push([nr, nc]);
          }
        }
      }
      cur = null;
      if (best === -1 || sizes[k] > sizes[best]) best = k;
      snap({ text: `island #${k + 1} done — ${sizes[k]} cell${sizes[k] === 1 ? '' : 's'}`, tone: 'hit' },
           area ? `Area ${sizes[k]}. Largest so far: ${sizes[best]}.`
                : 'Every cell of this island is marked. Back to the scan.');
    }
    snap({ text: area ? `largest island: ${best < 0 ? 0 : sizes[best]}` : `${sizes.length} island${sizes.length === 1 ? '' : 's'}`, tone: 'hit' },
         'Each cell was visited by the scan once and flooded at most once: O(m · n).');
    return frames;
  }

  /* Walls and Gates / Rotting Oranges: one BFS seeded with every source at once. */
  function multiSource({ mode, grid }) {
    const gates = mode === 'gates';
    const R = grid.length, C = grid[0].length;
    const dist = grid.map(rw => rw.map(() => -1));
    let q = [];
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      if (grid[r][c] === (gates ? 0 : 2)) { dist[r][c] = 0; q.push([r, c]); }
    }
    let level = 0;
    const log = [];
    const frames = [];
    const show = (r, c) => {
      const v = grid[r][c], d = dist[r][c];
      if (gates) {
        if (v === -1) return cell('#', 'done');
        if (v === 0) return cell('G', 'note');
        if (d < 0) return cell('∞', 'idle');
        return cell(d, d === level ? 'active' : 'inwin');
      }
      if (v === 0) return cell('·', 'done');
      if (d < 0) return cell('1', 'idle');
      return cell(d === 0 ? 'R' : d, d === level && d > 0 ? 'active' : 'miss');
    };
    const snap = (banner, note) => frames.push({
      grid: { caption: gates ? 'rooms · G gate, # wall, number = distance' : 'grid · R rotten at the start, 1 fresh, number = minute it rotted',
              cells: grid.map((rw, r) => rw.map((_, c) => show(r, c))) },
      side: { title: gates ? 'wave → rooms' : 'minute → rotted', entries: log.slice() },
      banner, note,
    });
    snap({ text: `${q.length} source${q.length === 1 ? '' : 's'} in the queue at distance 0`, tone: 'note' },
         gates ? 'Every gate goes into ONE queue before the search starts. Waves then spread from all of them together, '
                 + 'so the first wave to reach a room comes from its nearest gate.'
               : 'Every rotten orange goes into the queue first. Each pass over the current queue is one minute.');
    let fresh = 0;
    if (!gates) for (const rw of grid) for (const v of rw) if (v === 1) fresh++;
    while (q.length && (gates || fresh)) {
      level++;
      const next = [];
      for (const [r, c] of q) for (const [dr, dc] of GDIRS) {
        const nr = r + dr, nc = c + dc;
        if (!inGrid(grid, nr, nc) || dist[nr][nc] >= 0) continue;
        if (gates ? grid[nr][nc] !== BIG : grid[nr][nc] !== 1) continue;
        dist[nr][nc] = level;
        next.push([nr, nc]);
      }
      if (!next.length) { level--; break; }
      if (!gates) fresh -= next.length;
      log.push({ k: gates ? `d=${level}` : `minute ${level}`, v: `${next.length}`, tone: 'idle' });
      log.forEach((e, i) => { e.tone = i === log.length - 1 ? 'hit' : 'idle'; });
      snap({ text: gates ? `wave ${level}: ${next.length} room${next.length === 1 ? '' : 's'} at distance ${level}`
                         : `minute ${level}: ${next.length} orange${next.length === 1 ? '' : 's'} rot${fresh ? ` · ${fresh} fresh left` : ''}`,
             tone: 'active' },
           gates ? 'Only rooms still at ∞ are filled. A filled room already has its shortest distance and is never touched again.'
                 : 'Fresh neighbours of last minute\'s rotten oranges rot now and join the queue for the next minute.');
      q = next;
    }
    if (gates) {
      const left = dist.flat().filter((d, i) => d < 0 && grid[Math.floor(i / C)][i % C] === BIG).length;
      snap({ text: left ? `done — ${left} room${left === 1 ? '' : 's'} can reach no gate and stay ∞` : 'done — every room has its distance', tone: 'hit' },
           'Each cell entered the queue at most once: O(m · n), however many gates there are.');
    } else {
      snap(fresh ? { text: `stuck — ${fresh} fresh orange${fresh === 1 ? '' : 's'} can never rot: return -1`, tone: 'miss' }
                 : { text: `no fresh oranges left after ${level} minute${level === 1 ? '' : 's'}`, tone: 'hit' },
           'Stop as soon as no fresh orange remains, so a last empty round is never counted as a minute.');
    }
    return frames;
  }

  /* Pacific Atlantic: climb from each ocean's edges, keep the cells both reach. */
  function oceansViz({ grid }) {
    const R = grid.length, C = grid[0].length;
    const pac = grid.map(rw => rw.map(() => false));
    const atl = grid.map(rw => rw.map(() => false));
    let wave = new Set();
    const frames = [];
    const snap = (banner, note, extra) => frames.push({
      grid: { caption: 'heights · cyan reaches Pacific, violet Atlantic, green both',
              cells: grid.map((rw, r) => rw.map((v, c) => cell(v,
                wave.has(r * C + c) ? 'active' : pac[r][c] && atl[r][c] ? 'hit'
                : pac[r][c] ? 'inwin' : atl[r][c] ? 'note' : 'idle'))) },
      side: extra, banner, note,
    });
    snap({ text: 'reverse the flow', tone: 'note' },
         'Water runs downhill to an ocean. Run it backwards instead: start on each ocean\'s edge and climb to '
         + 'neighbours that are <b>equal or higher</b>. Every cell you reach drains into that ocean.');
    const flood = (seen, seeds, name, tone) => {
      let front = [];
      for (const [r, c] of seeds) if (!seen[r][c]) { seen[r][c] = true; front.push([r, c]); }
      let step = 0;
      while (front.length) {
        wave = new Set(front.map(([r, c]) => r * C + c));
        snap({ text: `${name} climb, step ${step}: ${front.length} cell${front.length === 1 ? '' : 's'}`, tone },
             step === 0 ? `Every cell on the ${name} edges drains straight into the ${name}.`
                        : 'These cells are at least as high as a neighbour already known to drain there.');
        const next = [];
        for (const [r, c] of front) for (const [dr, dc] of GDIRS) {
          const nr = r + dr, nc = c + dc;
          if (inGrid(grid, nr, nc) && !seen[nr][nc] && grid[nr][nc] >= grid[r][c]) {
            seen[nr][nc] = true;
            next.push([nr, nc]);
          }
        }
        front = next;
        step++;
      }
      wave = new Set();
    };
    const top = [], bottom = [];
    for (let c = 0; c < C; c++) { top.push([0, c]); bottom.push([R - 1, c]); }
    for (let r = 0; r < R; r++) { top.push([r, 0]); bottom.push([r, C - 1]); }
    flood(pac, top, 'Pacific', 'inwin');
    flood(atl, bottom, 'Atlantic', 'note');
    const both = [];
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) if (pac[r][c] && atl[r][c]) both.push(`[${r},${c}]`);
    snap({ text: `${both.length} cell${both.length === 1 ? '' : 's'} reach both oceans`, tone: 'hit' },
         'The answer is the overlap. Two floods, each visiting a cell at most once: O(m · n).',
         { title: 'both', entries: both.map(k => ({ k, tone: 'hit' })) });
    return frames;
  }

  /* Surrounded Regions: flood the safe 'O's from the border, capture the rest. */
  function captureViz({ grid }) {
    const R = grid.length, C = grid[0].length;
    const b = grid.map(rw => rw.slice());
    let cur = null;
    const frames = [];
    const snap = (banner, note) => frames.push({
      grid: { caption: 'board · cyan = safe (reaches the border)',
              cells: b.map((rw, r) => rw.map((v, c) => {
                if (cur && cur[0] === r && cur[1] === c) return cell(v === 'S' ? 'O' : v, 'active');
                if (v === 'S') return cell('O', 'inwin');
                if (v === 'C') return cell('X', 'miss');
                if (v === 'K') return cell('O', 'hit');
                return cell(v, v === 'X' ? 'done' : 'idle');
              })) },
      banner, note,
    });
    snap({ text: 'which O cells are safe?', tone: 'note' },
         'Finding the surrounded regions directly is awkward. Find the <b>safe</b> ones instead: an O is safe '
         + 'exactly when it connects to an O on the border.');
    const mark = (r, c) => {
      if (!inGrid(b, r, c) || b[r][c] !== 'O') return;
      b[r][c] = 'S';
      cur = [r, c];
      snap({ text: `(${r},${c}) is safe`, tone: 'inwin' },
           'Connected to the border through other O cells, so this region can never be captured.');
      for (const [dr, dc] of GDIRS) mark(r + dr, c + dc);
    };
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      if ((r === 0 || c === 0 || r === R - 1 || c === C - 1) && b[r][c] === 'O') mark(r, c);
    }
    cur = null;
    let captured = 0;
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      if (b[r][c] === 'O') { b[r][c] = 'C'; captured++; } else if (b[r][c] === 'S') b[r][c] = 'K';
    }
    snap({ text: captured ? `captured ${captured} cell${captured === 1 ? '' : 's'}` : 'nothing to capture', tone: captured ? 'miss' : 'hit' },
         'One sweep: every O that was not marked safe is surrounded and becomes X; the safe ones go back to O. O(m · n).');
    return frames;
  }

  /* Positions on an ellipse, starting at the top, clockwise. */
  function ring(n, cx, cy, rx, ry) {
    return Array.from({ length: n }, (_, i) => {
      const a = -Math.PI / 2 + (2 * Math.PI * i) / n;
      return { x: cx + rx * Math.cos(a), y: cy + ry * Math.sin(a) };
    });
  }

  /* Clone Graph: DFS with an original -> copy map. */
  function cloneViz({ adj }) {
    const n = adj.length;
    const left = ring(n, 0.2, 0.5, 0.18, 0.42), right = ring(n, 0.8, 0.5, 0.18, 0.42);
    const copies = new Map();          // val -> true once copied
    const cloneEdges = new Map();      // "a-b" (a<b) -> count of directions added
    const frames = [];
    let cur = null, curEdge = null;
    const origEdges = [];
    adj.forEach((nbs, i) => nbs.forEach(nb => { if (i + 1 < nb) origEdges.push([i + 1, nb]); }));
    const snap = (banner, note) => frames.push({
      graph: {
        caption: 'original (left) · copy (right)', h: 220,
        nodes: [
          ...adj.map((_, i) => ({ id: `o${i + 1}`, label: i + 1, ...left[i],
                                  state: cur === i + 1 ? 'active' : copies.has(i + 1) ? 'inwin' : 'idle' })),
          ...[...copies.keys()].map(v => ({ id: `c${v}`, label: `${v}′`, ...right[v - 1],
                                            state: cur === v ? 'active' : 'hit' })),
        ],
        edges: [
          ...origEdges.map(([a, b]) => ({ a: `o${a}`, b: `o${b}`, state: 'idle' })),
          ...[...cloneEdges.entries()].map(([k, cnt]) => {
            const [a, b] = k.split('-').map(Number);
            return { a: `c${a}`, b: `c${b}`, state: curEdge === k ? 'active' : 'hit', dash: cnt < 2 };
          }),
        ],
      },
      side: { title: 'original → copy', entries: [...copies.keys()].map(v => ({ k: v, v: `${v}′`, tone: v === cur ? 'hit' : 'idle' })) },
      banner, note,
    });
    snap({ text: 'clone(1)', tone: 'note' },
         'DFS from the given node. The map from original to copy is what makes this work: the graph has cycles, '
         + 'and every time you meet an original you must hand back the <b>same</b> copy.');
    const clone = v => {
      if (frames.length > 70) return;
      if (copies.has(v)) {
        cur = v;
        snap({ text: `${v} is already in the map — reuse ${v}′`, tone: 'inwin' },
             'Without this check the DFS would walk round the cycle forever, creating copy after copy.');
        return;
      }
      copies.set(v, true);
      cur = v;
      snap({ text: `create ${v}′`, tone: 'active' },
           `Put ${v} → ${v}′ in the map <b>before</b> visiting the neighbours, so a cycle back to ${v} finds it.`);
      for (const nb of adj[v - 1]) {
        clone(nb);
        const k = `${Math.min(v, nb)}-${Math.max(v, nb)}`;
        cloneEdges.set(k, (cloneEdges.get(k) || 0) + 1);
        cur = v;
        curEdge = k;
        snap({ text: `${v}′.neighbors += ${nb}′`, tone: 'hit' },
             cloneEdges.get(k) < 2 ? `Dashed: so far only ${v}′ points at ${nb}′. The edge is solid once ${nb}′ points back.`
                                   : `Both directions now exist between ${Math.min(v, nb)}′ and ${Math.max(v, nb)}′.`);
        curEdge = null;
      }
    };
    clone(1);
    cur = null;
    snap({ text: `done — ${copies.size} new nodes, none shared with the original`, tone: 'hit' },
         'Every node was created once and every edge copied once in each direction: O(V + E).');
    return frames;
  }

  /* Course Schedule I/II: Kahn's algorithm on prerequisite -> course edges. */
  function topoViz({ n, pre, order: wantOrder }) {
    const next = Array.from({ length: n }, () => []);
    const indeg = new Array(n).fill(0);
    for (const [a, b] of pre) { next[b].push(a); indeg[a]++; }
    const lvl = new Array(n).fill(0);
    { // layout: longest prerequisite chain above each course
      const d = indeg.slice(), q = [];
      for (let i = 0; i < n; i++) if (!d[i]) q.push(i);
      while (q.length) { const x = q.shift(); for (const y of next[x]) { lvl[y] = Math.max(lvl[y], lvl[x] + 1); if (!--d[y]) q.push(y); } }
    }
    const maxL = Math.max(1, ...lvl);
    const byL = {};
    const pos = new Array(n);
    for (let i = 0; i < n; i++) (byL[lvl[i]] = byL[lvl[i]] || []).push(i);
    Object.entries(byL).forEach(([L, ids]) => ids.forEach((id, j) => {
      pos[id] = { x: +L / maxL, y: ids.length === 1 ? 0.5 : j / (ids.length - 1) };
    }));
    const deg = indeg.slice();
    const queued = new Set(), taken = [];
    let q = [];
    for (let i = 0; i < n; i++) if (!deg[i]) { q.push(i); queued.add(i); }
    const frames = [];
    let cur = -1, hot = null;
    const snap = (banner, note) => frames.push({
      graph: { caption: 'arrow b → a: take b before a · number above = prerequisites left', h: 200,
               nodes: Array.from({ length: n }, (_, i) => ({
                 id: i, label: i, ...pos[i], badge: deg[i],
                 state: i === cur ? 'active' : taken.includes(i) ? 'hit' : queued.has(i) ? 'inwin' : 'idle' })),
               edges: pre.map(([a, b]) => ({ a: b, b: a, dir: true,
                 state: hot && hot[0] === b && hot[1] === a ? 'active' : taken.includes(b) ? 'hit' : 'idle' })) },
      row: row(taken.length ? taken.map(v => cell(v, 'hit')) : [cell('—', 'idle')], wantOrder ? 'order' : 'taken'),
      row2: row(q.length ? q.map(v => cell(v, 'inwin')) : [cell('—', 'idle')], 'queue (no prerequisites left)'),
      banner, note,
    });
    snap({ text: `in-degrees counted · ${q.length} course${q.length === 1 ? '' : 's'} free to start`, tone: 'note' },
         'Count each course\'s prerequisites. Courses with none can be taken now: they start the queue.');
    while (q.length && frames.length < 60) {
      cur = q.shift();
      taken.push(cur);
      snap({ text: `take course ${cur}`, tone: 'active' },
           `Course ${cur} has nothing left to wait for. Taking it removes one prerequisite from each course that needed it.`);
      for (const d of next[cur]) {
        deg[d]--;
        hot = [cur, d];
        if (!deg[d]) { q.push(d); queued.add(d); }
        snap({ text: `course ${d}: ${deg[d]} prerequisite${deg[d] === 1 ? '' : 's'} left${deg[d] ? '' : ' → queue'}`, tone: deg[d] ? 'idle' : 'inwin' },
             deg[d] ? `Course ${d} still waits on ${deg[d]} other course${deg[d] === 1 ? '' : 's'}.`
                    : `Course ${d}'s last prerequisite is done, so it can be taken.`);
        hot = null;
      }
    }
    cur = -1;
    const ok = taken.length === n;
    snap(ok ? { text: wantOrder ? `order: [${taken.join(',')}]` : `all ${n} courses taken → true`, tone: 'hit' }
            : { text: `only ${taken.length} of ${n} taken — the rest sit on a cycle`, tone: 'miss' },
         ok ? 'Every course was taken after all its prerequisites. Each course and each edge was handled once: O(V + E).'
            : 'Courses on a cycle never reach zero prerequisites, so they never enter the queue.');
    return frames;
  }

  /* Graph Valid Tree / Connected Components / Redundant Connection: union-find. */
  function unionViz({ goal, n, edges }) {
    const oneBased = goal === 'redundant';
    const N = oneBased ? edges.length : n;
    const ids = Array.from({ length: N }, (_, i) => i + (oneBased ? 1 : 0));
    const at = ring(N, 0.5, 0.5, 0.42, 0.44);
    const posOf = new Map(ids.map((v, i) => [v, at[i]]));
    const parent = new Map(ids.map(v => [v, v]));
    const find = x => { while (parent.get(x) !== x) x = parent.get(x); return x; };
    const done = new Map();   // edge index -> 'hit' | 'miss'
    let curEdge = -1, comps = N;
    const frames = [];
    const groups = () => {
      const g = new Map();
      for (const v of ids) { const r = find(v); (g.get(r) || g.set(r, []).get(r)).push(v); }
      return [...g.values()];
    };
    const snap = (banner, note, focus = []) => {
      const big = new Set(groups().filter(gr => gr.length > 1).flat());
      frames.push({
        graph: { caption: `${goal === 'count' ? 'ships' : 'stations'} · edges in input order`, h: 200,
                 nodes: ids.map(v => ({ id: v, label: v, ...posOf.get(v),
                   state: focus.includes(v) ? (done.get(curEdge) === 'miss' ? 'miss' : 'active') : big.has(v) ? 'inwin' : 'idle' })),
                 edges: edges.map(([a, b], i) => ({ a, b, state: i === curEdge ? (done.get(i) || 'active') : done.get(i) || 'idle',
                                                    dash: !done.has(i) && i !== curEdge })) },
        // Index labels under the row are 0-based, so a 1-based graph gets an unused slot 0.
        row: row([...(oneBased ? [cell('·', 'done')] : []),
                  ...ids.map(v => cell(parent.get(v), parent.get(v) === v ? 'idle' : 'inwin'))], 'parent[node]'),
        side: { title: `components · ${comps}`, entries: groups().map(gr => ({ k: `{${gr.join(',')}}`, tone: gr.length > 1 ? 'inwin' : 'idle' })) },
        banner, note,
      });
    };
    snap(goal === 'tree' && edges.length !== N - 1
           ? { text: `${edges.length} edges for ${N} nodes — a tree needs exactly ${N - 1}`, tone: 'miss' }
           : { text: `${N} nodes, each its own component`, tone: 'note' },
         goal === 'tree' ? 'A tree is connected and has no cycle. The edge count alone already decides this one, '
                           + 'but watch union-find find the cycle too.'
         : goal === 'count' ? 'Start with one component per node. Every edge that joins two different components merges them.'
         : 'Add the links in order. The first link whose ends are already connected closes the loop — and it is the last loop link in the input.');
    for (let i = 0; i < edges.length; i++) {
      const [a, b] = edges[i];
      curEdge = i;
      const ra = find(a), rb = find(b);
      if (ra === rb) {
        done.set(i, 'miss');
        const verdict = goal === 'tree' ? ' → not a tree' : goal === 'redundant' ? ` → answer [${a},${b}]` : '';
        snap({ text: `[${a},${b}]: same root ${ra} — cycle${verdict}`, tone: 'miss' },
             goal === 'count' ? 'This edge lies inside one component: it closes a cycle and merges nothing, so the count stays.'
             : goal === 'tree' ? 'Both ends already share a root, so this edge closes a cycle. Not a tree.'
             : `Both ends are already connected, so this link closes the loop. Answer: [${a},${b}].`, [a, b]);
        if (goal !== 'count') { curEdge = -1; return frames; }
      } else {
        parent.set(ra, rb);
        comps--;
        done.set(i, 'hit');
        snap({ text: `[${a},${b}]: union ${ra} → ${rb} · ${comps} component${comps === 1 ? '' : 's'}`, tone: 'hit' },
             `Different roots (${ra} and ${rb}): point one root at the other. Two components become one.`, [a, b]);
      }
    }
    curEdge = -1;
    snap(goal === 'count' ? { text: `${comps} connected component${comps === 1 ? '' : 's'}`, tone: 'hit' }
         : { text: comps === 1 ? 'connected, no cycle — a valid tree' : `${comps} components — not connected, not a tree`,
             tone: comps === 1 ? 'hit' : 'miss' },
         'Each find walks up to a root; with path compression that is almost O(1), so the whole pass is about O(n + E).');
    return frames;
  }

  /* Word Ladder: BFS level by level over words one letter apart. */
  function ladderViz({ begin, end, words }) {
    const all = [begin, ...words.filter(w => w !== begin)];
    const one = (a, b) => { let d = 0; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) d++; return d === 1; };
    const links = [];
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) if (one(all[i], all[j])) links.push([i, j]);
    const level = new Map([[0, 1]]);
    { const q = [0]; while (q.length) { const x = q.shift(); for (const [a, b] of links) { const y = a === x ? b : b === x ? a : -1; if (y >= 0 && !level.has(y)) { level.set(y, level.get(x) + 1); q.push(y); } } } }
    const maxL = Math.max(...level.values());
    const cols = {};
    all.forEach((w, i) => { const L = level.has(i) ? level.get(i) : maxL + 1; (cols[L] = cols[L] || []).push(i); });
    const span = Math.max(...Object.keys(cols).map(Number)) - 1 || 1;
    const pos = new Map();
    Object.entries(cols).forEach(([L, idsL]) => idsL.forEach((id, j) => {
      pos.set(id, { x: (+L - 1) / span, y: idsL.length === 1 ? 0.5 : j / (idsL.length - 1) });
    }));
    const endIdx = all.indexOf(end);
    const seen = new Map([[0, 1]]), treeEdge = new Set();
    let front = [0], lv = 1;
    const frames = [];
    const snap = (banner, note) => frames.push({
      graph: { caption: 'words one letter apart are linked', h: 200, r: 18,
               nodes: all.map((w, i) => ({ id: i, label: w, ...pos.get(i),
                 state: front.includes(i) ? (i === endIdx ? 'hit' : 'active') : seen.has(i) ? 'inwin' : i === endIdx ? 'note' : 'idle' })),
               edges: links.map(([a, b]) => ({ a, b, state: treeEdge.has(`${a}-${b}`) ? 'hit' : 'idle' })) },
      row: row(front.map(i => cell(all[i], 'active')), `frontier · level ${lv}`),
      side: { title: 'level → words', entries: [...new Set(seen.values())].map(L => ({
        k: L, v: [...seen].filter(([, x]) => x === L).map(([i]) => all[i]).join(' '), tone: L === lv ? 'hit' : 'idle' })) },
      banner, note,
    });
    if (endIdx < 0) {
      snap({ text: `"${end}" is not in the word list → 0`, tone: 'miss' }, 'The last word of the chain must come from the list.');
      return frames;
    }
    snap({ text: `start at "${begin}" — level 1`, tone: 'note' },
         'BFS explores every chain of length 1, then 2, then 3… so the first time it reaches the end word, the chain is as short as possible.');
    while (front.length && frames.length < 40) {
      if (front.includes(endIdx)) {
        snap({ text: `"${end}" reached at level ${lv} → answer ${lv}`, tone: 'hit' },
             `${lv} words from "${begin}" to "${end}", counting both. A DFS could have found a longer chain first.`);
        return frames;
      }
      const next = [];
      for (const x of front) for (const [a, b] of links) {
        const y = a === x ? b : b === x ? a : -1;
        if (y >= 0 && !seen.has(y)) { seen.set(y, lv + 1); next.push(y); treeEdge.add(`${a}-${b}`); }
      }
      lv++;
      front = next;
      if (!front.length) break;
      snap({ text: `level ${lv}: ${front.map(i => all[i]).join(', ')}`, tone: 'active' },
           'Each word is generated from the previous level by changing one letter, and enters the queue only the first time it is seen.');
    }
    snap({ text: `"${end}" is unreachable → 0`, tone: 'miss' }, 'The queue ran dry before reaching the end word.');
    return frames;
  }

  /* ===================================================== advanced graphs (Ch12)
     Weighted shortest paths, Eulerian paths, spanning trees, min-max paths,
     topological order from words, and stop-limited Bellman-Ford. */

  function dijkstraPattern(input) {
    switch (input.mode) {
      case 'delay': return delayViz(input);
      case 'itinerary': return itineraryViz(input);
      case 'prim': return primViz(input);
      case 'swim': return swimViz(input);
      case 'alien': return alienViz(input);
      case 'flights': return flightsViz(input);
      default: return [];
    }
  }

  /* Directed edges, offset sideways when the reverse edge also exists. */
  function dirEdges(list, stateOf) {
    const has = new Set(list.map(([a, b]) => `${a}>${b}`));
    return list.map((e, i) => ({ a: e[0], b: e[1], dir: true, label: e[2],
                                 off: has.has(`${e[1]}>${e[0]}`) ? 5 : 0, state: stateOf(e, i) }));
  }

  const showInf = d => (d === Infinity ? '∞' : d);

  /* Network Delay Time: Dijkstra with a min-heap of (time, node). */
  function delayViz({ n, k, times }) {
    const ids = Array.from({ length: n }, (_, i) => i + 1);
    const at = ring(n, 0.5, 0.5, 0.42, 0.42);
    const pos = new Map(ids.map((v, i) => [v, at[i]]));
    const dist = new Map(ids.map(v => [v, Infinity]));
    const done = new Set();
    dist.set(k, 0);
    let heap = [[0, k]];
    let cur = null, hot = -1, hotTone = 'active';
    const frames = [];
    const snap = (banner, note) => frames.push({
      graph: { caption: 'relays · number above = best arrival time so far', h: 210,
               nodes: ids.map(v => ({ id: v, label: v, ...pos.get(v), badge: showInf(dist.get(v)),
                 state: v === cur ? 'active' : done.has(v) ? 'hit' : heap.some(h => h[1] === v) ? 'inwin' : 'idle' })),
               edges: dirEdges(times, (e, i) => i === hot ? hotTone : done.has(e[0]) ? 'hit' : 'idle') },
      side: { title: 'min-heap (time, relay)', entries: heap.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1])
                .map(([d, v]) => ({ k: `(${d}, ${v})`, tone: done.has(v) ? 'done' : 'idle' })) },
      banner, note,
    });
    snap({ text: `start at relay ${k}: time 0`, tone: 'note' },
         'Edges have different weights, so the relay reached in the fewest hops is not necessarily the earliest. '
         + 'Dijkstra always expands the earliest-arriving relay next.');
    while (heap.length && frames.length < 70) {
      heap.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      const [d, u] = heap.shift();
      if (done.has(u)) {
        cur = null;
        snap({ text: `pop (${d}, ${u}) — stale, relay ${u} is already final`, tone: 'idle' },
             'A relay can sit in the heap more than once. Only its first pop counts; later, dearer entries are skipped.');
        continue;
      }
      done.add(u);
      cur = u;
      snap({ text: `pop (${d}, ${u}) — relay ${u} is final at ${d}`, tone: 'hit' },
           'Nothing left in the heap is earlier, and weights are never negative, so no later route can beat this time.');
      times.forEach((e, i) => {
        if (e[0] !== u || done.has(e[1])) return;
        const nd = d + e[2];
        hot = i;
        if (nd < dist.get(e[1])) {
          const old = dist.get(e[1]);
          dist.set(e[1], nd);
          heap.push([nd, e[1]]);
          hotTone = 'active';
          snap({ text: `${u} → ${e[1]}: ${d} + ${e[2]} = ${nd} < ${showInf(old)} — improve`, tone: 'active' },
               `A faster way to reach relay ${e[1]}. Record it and push (${nd}, ${e[1]}).`);
        } else {
          hotTone = 'miss';
          snap({ text: `${u} → ${e[1]}: ${d} + ${e[2]} = ${nd} ≥ ${dist.get(e[1])} — no better`, tone: 'idle' },
               `Relay ${e[1]} can already be reached by time ${dist.get(e[1])}.`);
        }
        hot = -1;
      });
    }
    cur = null;
    const worst = Math.max(...dist.values());
    snap(worst === Infinity ? { text: 'some relay is unreachable → -1', tone: 'miss' }
                            : { text: `every relay is reached by time ${worst}`, tone: 'hit' },
         'The answer is the LATEST of the earliest arrival times. Each edge is relaxed once and each heap '
         + 'operation is O(log E): O(E log V).');
    return frames;
  }

  /* Reconstruct Itinerary: Hierholzer with a stack. */
  function itineraryViz({ tickets }) {
    const airports = [...new Set(tickets.flat())].sort();
    const at = ring(airports.length, 0.5, 0.5, 0.42, 0.42);
    const pos = new Map(airports.map((a, i) => [a, at[i]]));
    const out = new Map(airports.map(a => [a, []]));
    tickets.forEach(([a, b], i) => out.get(a).push([b, i]));
    for (const lst of out.values()) lst.sort((x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : 0));
    const used = new Set();
    const stack = ['JFK'];
    const route = [];
    let hot = -1;
    const frames = [];
    const snap = (banner, note) => frames.push({
      graph: { caption: 'tickets · used ones turn green', h: 210, r: 18,
               nodes: airports.map(a => ({ id: a, label: a, ...pos.get(a),
                 state: a === stack[stack.length - 1] ? 'active' : route.includes(a) ? 'hit' : stack.includes(a) ? 'inwin' : 'idle' })),
               edges: dirEdges(tickets, (e, i) => (i === hot ? 'active' : used.has(i) ? 'hit' : 'idle')) },
      row: row(stack.length ? stack.map(a => cell(a, 'inwin')) : [cell('—', 'idle')], 'stack (current walk)'),
      row2: row(route.length ? route.slice().reverse().map(a => cell(a, 'hit')) : [cell('—', 'idle')], 'itinerary, built from the end'),
      banner, note,
    });
    snap({ text: 'start at JFK', tone: 'note' },
         'Walk greedily: always take the alphabetically smallest unused ticket. Never undo a step — when you get stuck, '
         + 'the airport you are stuck at goes at the END of the itinerary.');
    while (stack.length && frames.length < 60) {
      const a = stack[stack.length - 1];
      const nxt = out.get(a).find(([, i]) => !used.has(i));
      if (nxt) {
        used.add(nxt[1]);
        hot = nxt[1];
        stack.push(nxt[0]);
        snap({ text: `${a} → ${nxt[0]} (smallest unused ticket from ${a})`, tone: 'active' },
             'Push the destination and keep walking from it.');
        hot = -1;
      } else {
        stack.pop();
        route.push(a);
        snap({ text: `stuck at ${a} — it goes at the front of what is left of the route`, tone: 'hit' },
             route.length === 1
               ? `${a} has no unused tickets out, so the trip must END here. Pop it; the walk resumes from the airport below it.`
               : `Every ticket out of ${a} is used. Pop it onto the itinerary and resume from the airport below.`);
      }
    }
    snap({ text: `itinerary: ${route.slice().reverse().join(' → ')}`, tone: 'hit' },
         'Popped airports come out in reverse order, so the itinerary is the pop order reversed. Every ticket is used '
         + 'exactly once and nothing is ever undone: O(E log E) for the sorting.');
    return frames;
  }

  /* Min Cost to Connect All Points: array Prim. */
  function primViz({ points }) {
    const n = points.length;
    const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const pos = points.map(([x, y]) => ({ x: (x - x0) / ((x1 - x0) || 1), y: 1 - (y - y0) / ((y1 - y0) || 1) }));
    const md = (i, j) => Math.abs(points[i][0] - points[j][0]) + Math.abs(points[i][1] - points[j][1]);
    const best = new Array(n).fill(Infinity), from = new Array(n).fill(-1), used = new Array(n).fill(false);
    best[0] = 0;
    const tree = [];
    let total = 0, cur = -1;
    const frames = [];
    const snap = (banner, note) => frames.push({
      graph: { caption: 'shelters by coordinates · number = cheapest cable in', h: 210,
               nodes: points.map((p, i) => ({ id: i, label: i, ...pos[i], badge: used[i] ? '' : showInf(best[i]),
                 state: i === cur ? 'active' : used[i] ? 'hit' : best[i] < Infinity ? 'inwin' : 'idle' })),
               edges: [
                 ...tree.map(([a, b]) => ({ a, b, state: 'hit', label: md(a, b) })),
                 ...points.map((_, v) => (!used[v] && from[v] >= 0 ? { a: from[v], b: v, state: 'inwin', dash: true, label: best[v] } : null)).filter(Boolean),
               ] },
      side: { title: `cables · total ${total}`, entries: tree.map(([a, b]) => ({ k: `${a}–${b}`, v: md(a, b), tone: 'hit' })) },
      banner, note,
    });
    snap({ text: 'grow the network from shelter 0', tone: 'note' },
         'Prim\'s algorithm: every round, add the cheapest cable from the network to a shelter not yet in it. '
         + 'Dashed lines are each outside shelter\'s cheapest known cable.');
    for (let round = 0; round < n && frames.length < 60; round++) {
      let u = -1;
      for (let v = 0; v < n; v++) if (!used[v] && (u < 0 || best[v] < best[u])) u = v;
      used[u] = true;
      cur = u;
      total += best[u];
      if (from[u] >= 0) tree.push([from[u], u]);
      snap(round === 0 ? { text: 'shelter 0 joins first (cost 0)', tone: 'hit' }
                       : { text: `add cable ${from[u]}–${u} (${best[u]}) · total ${total}`, tone: 'hit' },
           round === 0 ? 'Any shelter can start the tree.'
                       : `Shelter ${u} had the cheapest cable of all the outside shelters. It may hang off any shelter already connected, not just the newest one.`);
      let changed = 0;
      for (let v = 0; v < n; v++) {
        if (used[v]) continue;
        const d = md(u, v);
        if (d < best[v]) { best[v] = d; from[v] = u; changed++; }
      }
      if (changed && round < n - 1) {
        snap({ text: `update from ${u}: ${changed} shelter${changed === 1 ? '' : 's'} now closer`, tone: 'inwin' },
             `Only distances from the newcomer ${u} can improve anything, so one O(n) pass keeps every best[] current.`);
      }
    }
    cur = -1;
    snap({ text: `all ${n} shelters connected · total ${total}`, tone: 'hit' },
         `${n - 1} cables, no loops. n rounds of an O(n) scan: O(n²), which suits a graph where every pair is an edge.`);
    return frames;
  }

  /* Swim in Rising Water: Dijkstra where a route costs its maximum. */
  function swimViz({ grid }) {
    const n = grid.length;
    const best = grid.map(r => r.map(() => Infinity));
    const par = grid.map(r => r.map(() => null));
    const popped = grid.map(r => r.map(() => false));
    best[0][0] = grid[0][0];
    let heap = [[grid[0][0], 0, 0]];
    let cur = null, path = new Set();
    const frames = [];
    const snap = (banner, note) => frames.push({
      grid: { caption: 'shield hour per sector · cyan = settled, violet = waiting in the heap',
              cells: grid.map((r, i) => r.map((v, j) => cell(v,
                path.has(i * n + j) ? 'hit' : cur && cur[0] === i && cur[1] === j ? 'active'
                : popped[i][j] ? 'inwin' : best[i][j] < Infinity ? 'note' : 'idle'))) },
      side: { title: 'heap (time, cell)', entries: heap.slice().sort((a, b) => a[0] - b[0]).slice(0, 9)
                .map(([t, r, c]) => ({ k: `(${t}, ${r},${c})`, tone: 'idle' })) },
      banner, note,
    });
    snap({ text: `start at (0,0): time ${grid[0][0]}`, tone: 'note' },
         'A route needs as long as its HIGHEST sector. Dijkstra works with that cost: always settle the waiting '
         + 'sector with the smallest time, where stepping in costs max(time so far, its hour).');
    while (heap.length && frames.length < 70) {
      heap.sort((a, b) => a[0] - b[0]);
      const [t, r, c] = heap.shift();
      if (popped[r][c]) continue;
      popped[r][c] = true;
      cur = [r, c];
      if (r === n - 1 && c === n - 1) {
        for (let p = [r, c]; p; p = par[p[0]][p[1]]) path.add(p[0] * n + p[1]);
        cur = null;
        snap({ text: `corner reached — answer ${t}`, tone: 'hit' },
             'The first time the target is settled its time is final. The green route never rises above it — even though it winds away from the corner.');
        return frames;
      }
      let pushed = 0;
      for (const [dr, dc] of GDIRS) {
        const nr = r + dr, nc = c + dc;
        if (!inGrid(grid, nr, nc) || popped[nr][nc]) continue;
        const nt = Math.max(t, grid[nr][nc]);
        if (nt < best[nr][nc]) { best[nr][nc] = nt; par[nr][nc] = [r, c]; heap.push([nt, nr, nc]); pushed++; }
      }
      snap({ text: `settle (${r},${c}) at time ${t}`, tone: 'active' },
           pushed ? `Its unsettled neighbours wait in the heap at max(${t}, their own hour).`
                  : 'No neighbour improves; the heap decides what comes next.');
    }
    return frames;
  }

  /* Alien Dictionary: edges from adjacent words, then Kahn's algorithm. */
  function alienViz({ words }) {
    const letters = [...new Set(words.join(''))].sort();
    const at = ring(letters.length, 0.5, 0.5, 0.4, 0.42);
    const pos = new Map(letters.map((c, i) => [c, at[i]]));
    const edges = [];
    const frames = [];
    let pairRow = null, pairRow2 = null, hotEdge = -1, deg = null, order = [], queue = [], cur = null;
    const snap = (banner, note) => frames.push({
      graph: { caption: 'letters · arrow x → y means x sorts before y', h: 200,
               nodes: letters.map(c => ({ id: c, label: c, ...pos.get(c), badge: deg ? deg.get(c) : null,
                 state: c === cur ? 'active' : order.includes(c) ? 'hit' : queue.includes(c) ? 'inwin' : 'idle' })),
               edges: edges.map(([a, b], i) => ({ a, b, dir: true, state: i === hotEdge ? 'active' : order.includes(a) ? 'hit' : 'idle' })) },
      row: pairRow || row(order.length ? order.map(c => cell(c, 'hit')) : [cell('—', 'idle')], 'alphabet so far'),
      row2: pairRow2 || row(queue.length ? queue.map(c => cell(c, 'inwin')) : [cell('—', 'idle')], 'queue (nothing left before them)'),
      banner, note,
    });
    snap({ text: `${words.length} sorted words, ${letters.length} letters`, tone: 'note' },
         'Only neighbouring words carry information, and only at the first position where they differ.');
    for (let i = 0; i + 1 < words.length; i++) {
      const a = words[i], b = words[i + 1];
      let j = 0;
      while (j < Math.min(a.length, b.length) && a[j] === b[j]) j++;
      const mark = (w, other) => row(w.split('').map((ch, x) => cell(ch, x < j ? 'done' : x === j && j < other.length ? 'active' : 'idle')),
                                     w === a ? `words[${i}]` : `words[${i + 1}]`);
      pairRow = mark(a, b);
      pairRow2 = mark(b, a);
      if (j === Math.min(a.length, b.length)) {
        if (a.length > b.length) {
          snap({ text: `"${b}" is a prefix of "${a}" but comes after it → ""`, tone: 'miss' },
               'No alphabet puts a word after its own extension. The list is invalid.');
          return frames;
        }
        snap({ text: `"${a}" is a prefix of "${b}" — no information`, tone: 'idle' }, 'A shorter prefix always sorts first, whatever the alphabet.');
        continue;
      }
      const x = a[j], y = b[j];
      if (!edges.some(([p, q]) => p === x && q === y)) edges.push([x, y]);
      hotEdge = edges.findIndex(([p, q]) => p === x && q === y);
      snap({ text: `first difference at position ${j}: ${x} before ${y}`, tone: 'active' },
           `Everything before position ${j} matched, so ${x} vs ${y} decides the order of these two words. Letters after it say nothing.`);
      hotEdge = -1;
    }
    pairRow = pairRow2 = null;
    deg = new Map(letters.map(c => [c, 0]));
    for (const [, y] of edges) deg.set(y, deg.get(y) + 1);
    queue = letters.filter(c => deg.get(c) === 0);
    snap({ text: `${edges.length} rules found — now a topological sort`, tone: 'note' },
         'The number above each letter counts the letters that must come before it. Letters at 0 can go next.');
    while (queue.length && frames.length < 60) {
      cur = queue.shift();
      order.push(cur);
      for (const [p, q] of edges) if (p === cur) { deg.set(q, deg.get(q) - 1); if (deg.get(q) === 0) queue.push(q); }
      snap({ text: `place ${cur}`, tone: 'hit' }, `Nothing still unplaced must come before ${cur}.`);
    }
    cur = null;
    snap(order.length === letters.length ? { text: `alphabet: "${order.join('')}"`, tone: 'hit' }
                                         : { text: 'letters left on a cycle → ""', tone: 'miss' },
         order.length === letters.length ? 'Any order that respects every arrow is accepted. Building the rules touches each character once: O(total characters).'
                                         : 'Letters on a cycle never reach zero, so no alphabet exists.');
    return frames;
  }

  /* Cheapest Flights Within K Stops: k + 1 rounds of Bellman-Ford over a copy. */
  function flightsViz({ n, flights, src, dst, k }) {
    const ids = Array.from({ length: n }, (_, i) => i);
    const at = ring(n, 0.5, 0.5, 0.42, 0.42);
    let price = ids.map(v => (v === src ? 0 : Infinity));
    let next = price.slice();
    let hot = -1, hotTone = 'active', round = 0;
    const frames = [];
    const snap = (banner, note) => frames.push({
      graph: { caption: `cities · ${src} → ${dst} with at most ${k} stop${k === 1 ? '' : 's'}`, h: 200,
               nodes: ids.map(v => ({ id: v, label: v, ...at[v], badge: showInf(next[v]),
                 state: v === dst ? 'note' : v === src ? 'hit' : next[v] < Infinity ? 'inwin' : 'idle' })),
               edges: dirEdges(flights, (e, i) => (i === hot ? hotTone : 'idle')) },
      row: row(price.map(v => cell(showInf(v), 'idle')), `price after ${round} round${round === 1 ? '' : 's'} (read)`),
      row2: row(next.map((v, i) => cell(showInf(v), v !== price[i] ? 'active' : 'idle')), `next (written this round)`),
      banner, note,
    });
    snap({ text: `${k} stop${k === 1 ? '' : 's'} = at most ${k + 1} flight${k ? 's' : ''} → ${k + 1} rounds`, tone: 'note' },
         'After round i, price[v] is the cheapest cost using at most i flights. Each round reads LAST round\'s prices and writes a copy.');
    for (round = 0; round <= k; round++) {
      next = price.slice();
      flights.forEach(([a, b, p], i) => {
        if (frames.length > 70) return;
        hot = i;
        if (price[a] !== Infinity && price[a] + p < next[b]) {
          next[b] = price[a] + p;
          hotTone = 'active';
          snap({ text: `round ${round + 1}: ${a} → ${b} gives ${price[a]} + ${p} = ${next[b]}`, tone: 'active' },
               `Uses price[${a}] from the previous round, never a value written earlier in this one.`);
        } else {
          hotTone = 'miss';
          snap({ text: `round ${round + 1}: ${a} → ${b} — ${price[a] === Infinity ? `${a} not reached yet` : 'no improvement'}`, tone: 'idle' },
               price[a] === Infinity ? `City ${a} could not be reached with ${round} flight${round === 1 ? '' : 's'}, so its outgoing flight cannot be used this round.`
                                     : `${price[a]} + ${p} is not cheaper than ${next[b]}.`);
        }
        hot = -1;
      });
      price = next;
    }
    round = k + 1;
    snap(price[dst] === Infinity ? { text: `no route within ${k} stops → -1`, tone: 'miss' }
                                 : { text: `cheapest with at most ${k} stop${k === 1 ? '' : 's'}: ${price[dst]}`, tone: 'hit' },
         `${k + 1} rounds over every flight: O(k · E). Relaxing in place would have let one round chain several flights.`);
    return frames;
  }

  /* ======================================================= 1-D DP (Ch13)
     Each mode fills its table left to right and shows which earlier cells the
     current cell was built from. */

  function dp1d(input) {
    switch (input.mode) {
      case 'stairs': return stairsViz(input);
      case 'mincost': return minCostViz(input);
      case 'rob': return robViz(input.nums, null);
      case 'rob2': return rob2Viz(input);
      case 'palindrome': return palViz(input);
      case 'decode': return decodeViz(input);
      case 'coins': return coinsViz(input);
      case 'product': return productViz(input);
      case 'wordbreak': return wordBreakViz(input);
      case 'lis': return lisViz(input);
      case 'partition': return partitionViz(input);
      default: return [];
    }
  }

  function stairsViz({ n }) {
    const ways = [1, 1];
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(Array.from({ length: n + 1 }, (_, k) => cell(k < ways.length ? ways[k] : '', k === i ? 'active'
        : i >= 2 && (k === i - 1 || k === i - 2) ? 'inwin' : k < ways.length ? 'done' : 'idle')), 'ways[i] · ways to stand on step i'),
      pointers: i >= 2 ? [{ i: i - 2, label: 'i-2', tone: 'cyan' }, { i: i - 1, label: 'i-1', tone: 'cyan' }, { i, label: 'i' }] : [],
      banner, note,
    });
    snap(-1, { text: 'ways[0] = 1, ways[1] = 1', tone: 'note' },
         'One way to stand on the ground (do nothing) and one way to reach step 1. Every later step is reached '
         + 'by a final 1-step or a final 2-step.');
    for (let i = 2; i <= n; i++) {
      ways.push(ways[i - 1] + ways[i - 2]);
      snap(i, { text: `ways[${i}] = ${ways[i - 1]} + ${ways[i - 2]} = ${ways[i]}`, tone: 'active' },
           `Routes to step ${i} end with a 1-step from step ${i - 1} (${ways[i - 1]} of them) or a 2-step from step ${i - 2} (${ways[i - 2]}). The groups never overlap, so add them.`);
    }
    snap(n, { text: `${ways[n]} ways to climb ${n} steps`, tone: 'hit' },
         'Each value is computed once from two neighbours: O(n) time. Only the last two are ever needed, so O(1) space.');
    return frames;
  }

  function minCostViz({ cost }) {
    const n = cost.length;
    const dp = [0, 0];
    const from = [-1, -1];
    const frames = [];
    const snap = (i, banner, note, path) => frames.push({
      row: row(cost.map((c, k) => cell(c, path ? (path.has(k) ? 'hit' : 'idle') : i >= 2 && (k === i - 1 || k === i - 2) ? 'inwin' : 'idle')), 'cost[i]'),
      row2: row(Array.from({ length: n + 1 }, (_, k) => cell(k < dp.length ? dp[k] : '', k === i ? 'active'
        : k < dp.length ? 'done' : 'idle')), 'dp[i] · cheapest way to stand on i (i = n is the top)'),
      pointers2: i >= 0 ? [{ i, label: i === n ? 'top' : 'i' }] : [],
      banner, note,
    });
    snap(-1, { text: 'dp[0] = dp[1] = 0 — start on either for free', tone: 'note' },
         'You pay a step\'s cost when you leave it. The top is one past the last step.');
    for (let i = 2; i <= n; i++) {
      const a = dp[i - 1] + cost[i - 1], b = dp[i - 2] + cost[i - 2];
      dp.push(Math.min(a, b));
      from.push(a <= b ? i - 1 : i - 2);
      snap(i, { text: `dp[${i}] = min(${dp[i - 1]} + ${cost[i - 1]}, ${dp[i - 2]} + ${cost[i - 2]}) = ${dp[i]}`, tone: 'active' },
           `Either leave step ${i - 1} (1 step) or step ${i - 2} (2 steps), paying that step's cost.`);
    }
    const path = new Set();
    for (let k = from[n]; k >= 0; k = from[k]) path.add(k);
    snap(n, { text: `cheapest climb: ${dp[n]}`, tone: 'hit' },
         'Green: the steps actually paid for. Note the answer is dp[n], the top — not dp[n - 1], the last step.', path);
    return frames;
  }

  function robViz(nums, caption) {
    const n = nums.length;
    const best = [];
    const frames = [];
    const snap = (i, banner, note, taken) => frames.push({
      row: row(nums.map((v, k) => cell(v, taken && taken.has(k) ? 'hit' : k === i ? 'active' : k === i - 2 ? 'inwin' : 'idle')), caption || 'nums · money per house'),
      row2: row(nums.map((_, k) => cell(k < best.length ? best[k] : '', k === i ? 'active' : (k === i - 1 || k === i - 2) && k >= 0 ? 'inwin' : k < best.length ? 'done' : 'idle')), 'best[i] · best total using houses 0..i'),
      pointers: i >= 0 && i < n ? [{ i, label: 'i' }] : [],
      banner, note,
    });
    snap(-1, { text: 'rob it, or skip it', tone: 'note' },
         'At each house: skip it and keep best[i - 1], or rob it and add it to best[i - 2] (the house before it is off-limits).');
    for (let i = 0; i < n; i++) {
      const skip = i >= 1 ? best[i - 1] : 0, take = (i >= 2 ? best[i - 2] : 0) + nums[i];
      best.push(Math.max(skip, take));
      snap(i, { text: `best[${i}] = max(skip ${skip}, rob ${take}) = ${best[i]}`, tone: take > skip ? 'hit' : 'idle' },
           take > skip ? `Robbing house ${i} wins: ${i >= 2 ? `best[${i - 2}]` : '0'} + ${nums[i]} = ${take}.`
                       : `Skipping house ${i} is at least as good: best[${i - 1}] = ${skip}.`);
    }
    const taken = new Set();
    for (let i = n - 1; i >= 0;) {
      if (i === 0 || best[i] !== best[i - 1]) { taken.add(i); i -= 2; } else i--;
    }
    snap(n, { text: `best total: ${best[n - 1]}`, tone: 'hit' },
         'Green: the houses robbed (traced back through the table). Each value used only the two before it: O(n) time, O(1) space.', taken);
    return frames;
  }

  function rob2Viz({ nums }) {
    const n = nums.length;
    const run = (lo, hi) => { let a = 0, b = 0; for (let i = lo; i <= hi; i++) [a, b] = [b, Math.max(b, a + nums[i])]; return b; };
    const frames = [];
    const pass = (lo, hi, label, tone) => {
      let a = 0, b = 0;
      for (let i = lo; i <= hi; i++) {
        [a, b] = [b, Math.max(b, a + nums[i])];
        frames.push({
          row: row(nums.map((v, k) => cell(v, k < lo || k > hi ? 'done' : k === i ? 'active' : k < i ? tone : 'idle')), `ring · ${label}`),
          pointers: [{ i, label: 'i' }],
          side: { title: label, entries: [{ k: 'best two back', v: a }, { k: 'best so far', v: b, tone: 'hit' }] },
          banner: { text: `${label}: best so far ${b}`, tone: 'active' },
          note: `Same rule as a straight street. House ${lo === 0 ? n - 1 : 0} is out of this pass, so the ring's first and last houses can never both be robbed.`,
        });
      }
    };
    frames.push({
      row: row(nums.map(v => cell(v, 'idle')), 'ring · first and last houses are neighbours'),
      banner: { text: 'split the ring into two streets', tone: 'note' },
      note: 'A ring forbids robbing both house 0 and house n - 1. So solve two straight streets: without the last house, and without the first.',
    });
    pass(0, n - 2, 'without the last house', 'inwin');
    pass(1, n - 1, 'without the first house', 'note');
    const a = run(0, n - 2), b = run(1, n - 1);
    frames.push({
      row: row(nums.map(v => cell(v, 'idle')), 'ring'),
      side: { title: 'answers', entries: [{ k: 'skip last', v: a, tone: a >= b ? 'hit' : 'idle' }, { k: 'skip first', v: b, tone: b > a ? 'hit' : 'idle' }] },
      banner: { text: `answer: max(${a}, ${b}) = ${Math.max(a, b)}`, tone: 'hit' },
      note: 'Two linear passes: O(n). With a single house both streets are empty — that case must return the house itself.',
    });
    return frames;
  }

  function palViz({ s, want }) {
    const n = s.length;
    const found = [];
    let best = [0, 0];
    const frames = [];
    const snap = (lo, hi, state, banner, note) => frames.push({
      // On a mismatch only the two end letters are wrong; the inside is still a palindrome.
      row: row(s.split('').map((ch, k) => cell(ch, k >= lo && k <= hi ? (state === 'miss' && k !== lo && k !== hi ? 'inwin' : state)
        : k >= best[0] && k <= best[1] && want === 'longest' ? 'hit' : 'idle')), 's'),
      window: lo <= hi ? { lo, hi } : null,
      side: want === 'longest' ? { title: 'longest so far', entries: [{ k: `"${s.slice(best[0], best[1] + 1)}"`, tone: 'hit' }] }
                               : { title: `palindromes · ${found.length}`, entries: found.slice(-12).map(k => ({ k: `"${k}"`, tone: 'idle' })) },
      banner, note,
    });
    snap(1, 0, 'idle', { text: `${2 * n - 1} centres: ${n} letters + ${n - 1} gaps`, tone: 'note' },
         'Every palindrome has a centre — a letter (odd length) or the gap between two letters (even length). Expand from each one while the ends match.');
    for (let c = 0; c < 2 * n - 1 && frames.length < 70; c++) {
      let lo = Math.floor(c / 2), hi = Math.floor((c + 1) / 2);
      const kind = lo === hi ? `letter ${lo}` : `gap ${lo}|${hi}`;
      while (lo >= 0 && hi < n && s[lo] === s[hi]) {
        found.push(s.slice(lo, hi + 1));
        if (hi - lo > best[1] - best[0]) best = [lo, hi];
        snap(lo, hi, 'inwin', { text: `centre ${kind}: "${s.slice(lo, hi + 1)}" is a palindrome`, tone: 'hit' },
             want === 'longest' ? 'The ends match, so the palindrome grows by one on each side.'
                                : 'Each successful expansion is one more palindromic substring.');
        lo--; hi++;
      }
      if (lo >= 0 && hi < n) {
        snap(lo, hi, 'miss', { text: `centre ${kind}: '${s[lo]}' ≠ '${s[hi]}' — stop`, tone: 'miss' },
             'A mismatch at the ends means no longer palindrome can share this centre.');
      }
    }
    snap(1, 0, 'idle', want === 'longest' ? { text: `longest: "${s.slice(best[0], best[1] + 1)}"`, tone: 'hit' }
                                          : { text: `${found.length} palindromic substrings`, tone: 'hit' },
         '2n - 1 centres, each expanding at most n/2 times: O(n²) time and O(1) space.');
    return frames;
  }

  function decodeViz({ s }) {
    const n = s.length;
    const dp = [1];
    const frames = [];
    const snap = (i, win, banner, note) => frames.push({
      row: row(s.split('').map((ch, k) => cell(ch, win && k >= win.lo && k <= win.hi ? 'active' : k < i ? 'done' : 'idle')), 's'),
      window: win,
      row2: row(Array.from({ length: n + 1 }, (_, k) => cell(k < dp.length ? dp[k] : '', k === i ? 'active' : k < dp.length ? 'done' : 'idle')), 'ways[i] · decodings of the first i digits'),
      banner, note,
    });
    snap(0, null, { text: 'ways[0] = 1 — the empty prefix', tone: 'note' },
         'The last letter of a decoding uses either the last digit alone or the last two digits together.');
    for (let i = 1; i <= n; i++) {
      const one = s[i - 1] !== '0' ? dp[i - 1] : 0;
      const pair = i >= 2 ? s.slice(i - 2, i) : '';
      const pairOk = i >= 2 && (pair[0] === '1' || (pair[0] === '2' && pair[1] <= '6'));
      const two = pairOk ? dp[i - 2] : 0;
      dp.push(one + two);
      snap(i, { lo: Math.max(0, i - 2), hi: i - 1 }, { text: `ways[${i}] = ${one} + ${two} = ${dp[i]}`, tone: dp[i] ? 'active' : 'miss' },
           `"${s[i - 1]}" alone ${s[i - 1] === '0' ? 'is not a letter (no code for 0)' : `is a letter, adding ways[${i - 1}]`}`
           + (i >= 2 ? `; "${pair}" ${pairOk ? `is a letter, adding ways[${i - 2}]` : 'is not a letter (must be 10–26, no leading zero)'}.` : '.'));
    }
    snap(n + 1, null, { text: `${dp[n]} decoding${dp[n] === 1 ? '' : 's'}`, tone: dp[n] ? 'hit' : 'miss' },
         'One pass, two look-backs per digit: O(n) time, O(1) space if you keep only the last two values.');
    return frames;
  }

  function coinsViz({ coins, amount }) {
    const INF = Infinity;
    const dp = [0];
    const pick = [null];
    const frames = [];
    const snap = (a, used, banner, note) => frames.push({
      row: row(Array.from({ length: amount + 1 }, (_, k) => cell(k < dp.length ? (dp[k] === INF ? '∞' : dp[k]) : '',
        k === a ? 'active' : used != null && k === a - used ? 'inwin' : k < dp.length ? 'done' : 'idle')), 'fewest[a] · fewest coins summing to a'),
      pointers: a >= 0 && a <= amount ? [{ i: a, label: 'a' }, ...(used != null ? [{ i: a - used, label: `a-${used}`, tone: 'cyan' }] : [])] : [],
      side: { title: 'coins', entries: coins.map(c => ({ k: c, tone: c === used ? 'hit' : 'idle' })) },
      banner, note,
    });
    snap(0, null, { text: 'fewest[0] = 0', tone: 'note' },
         'Build every amount from 0 up. For amount a, try each coin as the LAST coin: 1 + fewest[a - coin].');
    for (let a = 1; a <= amount; a++) {
      let best = INF, used = null;
      for (const c of coins) if (c <= a && dp[a - c] + 1 < best) { best = dp[a - c] + 1; used = c; }
      dp.push(best);
      pick.push(used);
      snap(a, used, best === INF ? { text: `fewest[${a}] = ∞ — no coin fits`, tone: 'miss' }
                                 : { text: `fewest[${a}] = 1 + fewest[${a - used}] = ${best} (last coin ${used})`, tone: 'active' },
           best === INF ? `No coin leads to a reachable smaller amount, so ${a} cannot be made.`
                        : `Every coin was tried as the last one; ${used} gives the fewest.`);
    }
    const parts = [];
    for (let a = amount; a > 0 && pick[a] != null; a -= pick[a]) parts.push(pick[a]);
    snap(amount + 1, null, dp[amount] === INF ? { text: `${amount} cannot be made → -1`, tone: 'miss' }
                                              : { text: `${amount} = ${parts.join(' + ')} → ${dp[amount]} coins`, tone: 'hit' },
         `Greedy would grab the biggest coin first; the table tries them all. O(amount × coins) time.`);
    return frames;
  }

  function productViz({ nums }) {
    let hi = nums[0], lo = nums[0], best = nums[0];
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === i ? 'active' : k < i ? 'done' : 'idle')), 'nums'),
      pointers: [{ i, label: 'i' }],
      side: { title: 'ending at i', entries: [{ k: 'max', v: hi, tone: 'hit' }, { k: 'min', v: lo, tone: 'miss' }, { k: 'best', v: best, tone: 'note' }] },
      banner, note,
    });
    snap(0, { text: `start: max = min = best = ${nums[0]}`, tone: 'note' },
         'Keep the largest AND the smallest product of a subarray ending here. A negative number turns the smallest into the largest.');
    for (let i = 1; i < nums.length; i++) {
      const x = nums[i], a = hi * x, b = lo * x;
      hi = Math.max(x, a, b);
      lo = Math.min(x, a, b);
      best = Math.max(best, hi);
      snap(i, { text: `x = ${x}: max = ${hi}, min = ${lo}, best = ${best}`, tone: x < 0 ? 'miss' : 'active' },
           x < 0 ? `${x} is negative: the old minimum × ${x} can become the new maximum, which is why the minimum was kept.`
           : x === 0 ? 'A zero resets both: any subarray through it has product 0.'
                     : `Candidates: ${x} alone, old max × ${x}, old min × ${x}.`);
    }
    snap(nums.length - 1, { text: `largest product: ${best}`, tone: 'hit' }, 'One pass with two running values: O(n) time, O(1) space.');
    return frames;
  }

  function wordBreakViz({ s, words }) {
    const n = s.length;
    const ok = [true];
    const via = [null];
    const frames = [];
    const snap = (win, i, banner, note) => frames.push({
      row: row(s.split('').map((ch, k) => cell(ch, win && k >= win.lo && k <= win.hi ? 'active' : 'idle')), 's'),
      window: win,
      row2: row(Array.from({ length: n + 1 }, (_, k) => cell(k < ok.length ? (ok[k] ? 'T' : '·') : '', k === i ? (ok[k] ? 'hit' : 'miss')
        : k < ok.length && ok[k] ? 'inwin' : 'idle')), 'ok[i] · first i letters can be split'),
      side: { title: 'dictionary', entries: words.map(w => ({ k: w, tone: win && s.slice(win.lo, win.hi + 1) === w ? 'hit' : 'idle' })) },
      banner, note,
    });
    snap(null, 0, { text: 'ok[0] = true — the empty prefix', tone: 'note' },
         'ok[i] asks only whether the first i letters can be cut into words — not how. A word ending at i works if ok is true where it starts.');
    for (let i = 1; i <= n; i++) {
      const w = words.find(x => x.length <= i && ok[i - x.length] && s.slice(i - x.length, i) === x);
      ok.push(Boolean(w));
      via.push(w || null);
      if (w) {
        snap({ lo: i - w.length, hi: i - 1 }, i, { text: `ok[${i}]: "${w}" ends here and ok[${i - w.length}] is true`, tone: 'hit' },
             `The first ${i - w.length} letters can be split, and "${w}" covers the rest of the first ${i}.`);
      } else if (i === n || frames.length < 30) {
        snap(null, i, { text: `ok[${i}] = false`, tone: 'idle' }, `No dictionary word ends at ${i} with a splittable prefix before it.`);
      }
    }
    const cut = [];
    if (ok[n]) for (let i = n; i > 0; i -= via[i].length) cut.unshift(via[i]);
    snap(null, n, ok[n] ? { text: `true: ${cut.join(' · ')}`, tone: 'hit' } : { text: 'false', tone: 'miss' },
         'n + 1 positions, each checking the words that could end there: O(n · L²) with a hash set.');
    return frames;
  }

  function lisViz({ nums }) {
    const tails = [];
    const frames = [];
    const snap = (i, at, kind, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === i ? 'active' : k < i ? 'done' : 'idle')), 'nums'),
      pointers: i >= 0 ? [{ i, label: 'x' }] : [],
      row2: row(tails.length ? tails.map((v, k) => cell(v, k === at ? kind : 'inwin')) : [cell('—', 'idle')], 'tails[k] · smallest end of an increasing run of length k + 1'),
      banner, note,
    });
    snap(-1, -1, 'idle', { text: 'patience: keep the smallest possible tails', tone: 'note' },
         'tails[k] is the smallest value that can END an increasing subsequence of length k + 1. Smaller tails leave more room to grow.');
    nums.forEach((x, i) => {
      let lo = 0, hi = tails.length;
      while (lo < hi) { const m = (lo + hi) >> 1; if (tails[m] < x) lo = m + 1; else hi = m; }
      const append = lo === tails.length;
      const old = tails[lo];
      tails[lo] = x;
      snap(i, lo, append ? 'hit' : 'active',
           append ? { text: `${x} beats every tail → length ${tails.length}`, tone: 'hit' }
                  : { text: `${x} replaces ${old} at length ${lo + 1}`, tone: 'active' },
           append ? `${x} extends the longest run found so far.`
                  : `Binary search found the first tail ≥ ${x}. A run of length ${lo + 1} can now end at ${x} instead of ${old} — same length, lower tail.`);
    });
    snap(nums.length, -1, 'idle', { text: `longest increasing subsequence: ${tails.length}`, tone: 'hit' },
         'tails is not itself a valid subsequence — only its LENGTH is the answer. n binary searches: O(n log n).');
    return frames;
  }

  function partitionViz({ nums }) {
    const total = nums.reduce((a, b) => a + b, 0);
    const frames = [];
    if (total % 2) {
      frames.push({ row: row(nums.map(v => cell(v, 'idle')), 'nums'), banner: { text: `total ${total} is odd → false`, tone: 'miss' },
                    note: 'Two equal halves need an even total.' });
      return frames;
    }
    const target = total / 2;
    let reach = new Set([0]);
    const snap = (i, fresh, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === i ? 'active' : k < i ? 'done' : 'idle')), 'nums'),
      row2: row(Array.from({ length: target + 1 }, (_, s) => cell(reach.has(s) ? s : '·', fresh.has(s) ? 'active' : s === target && reach.has(s) ? 'hit' : reach.has(s) ? 'inwin' : 'idle')),
                `reachable subset sums 0..${target} (target)`),
      banner, note,
    });
    snap(-1, new Set(), { text: `target = ${total} / 2 = ${target}`, tone: 'note' },
         'One half summing to the target means the rest sums to the target too. Track which sums some subset can reach.');
    nums.forEach((x, i) => {
      const fresh = new Set();
      for (const s of [...reach]) if (s + x <= target && !reach.has(s + x)) fresh.add(s + x);
      fresh.forEach(s => reach.add(s));
      snap(i, fresh, reach.has(target) ? { text: `${x}: target ${target} reached`, tone: 'hit' } : { text: `${x}: ${fresh.size} new sum${fresh.size === 1 ? '' : 's'}`, tone: 'active' },
           `Every sum reachable before ${x} is still reachable (leave ${x} out), and each one + ${x} becomes reachable (put it in).`);
    });
    snap(nums.length, new Set(), reach.has(target) ? { text: 'true — the target sum is reachable', tone: 'hit' } : { text: 'false — the target is never reached', tone: 'miss' },
         `At most ${target + 1} distinct sums, updated once per number: O(n · sum) instead of 2^n subsets.`);
    return frames;
  }

  /* ======================================================= 2-D DP (Ch14)
     Tables drawn as grids with a header row and column; each mode fills its
     table in dependency order and lights the cells the current one reads. */

  function dp2d(input) {
    switch (input.mode) {
      case 'paths': return pathsViz(input);
      case 'lcs': return lcsViz(input);
      case 'cooldown': return cooldownViz(input);
      case 'coin2': return coin2Viz(input);
      case 'target': return targetViz(input);
      case 'interleave': return interleaveViz(input);
      case 'lip': return lipViz(input);
      case 'distinct': return distinctViz(input);
      case 'edit': return editViz(input);
      case 'burst': return burstViz(input);
      case 'regex': return regexViz(input);
      default: return [];
    }
  }

  /* A labelled table. vals[i][j] may be '' for "not computed yet". */
  function table(rowLabels, colLabels, vals, stateOf, caption) {
    const cells = [[cell('', 'done'), ...colLabels.map(c => cell(c, 'note'))]];
    vals.forEach((rw, i) => cells.push([cell(rowLabels[i], 'note'),
      ...rw.map((v, j) => cell(v === '' || v == null ? '' : v, stateOf(i, j)))]));
    return { caption, cells };
  }

  function tableFill(opts) {
    /* Generic driver: order = list of [i, j]; compute(i, j) returns {v, from: [[i,j]...], banner, note}. */
    const { R, C, rowLabels, colLabels, caption, order, compute, intro, outro, side } = opts;
    const vals = Array.from({ length: R }, () => new Array(C).fill(''));
    const frames = [];
    let cur = null, from = [], path = new Set();
    const snap = (banner, note) => frames.push({
      grid: table(rowLabels, colLabels, vals, (i, j) => {
        const k = i * C + j;
        if (path.has(k)) return 'hit';
        if (cur && cur[0] === i && cur[1] === j) return 'active';
        if (from.some(([a, b]) => a === i && b === j)) return 'inwin';
        return vals[i][j] === '' ? 'idle' : 'done';
      }, caption),
      side: side ? side() : undefined,
      banner, note,
    });
    (opts.seed || []).forEach(([i, j, v]) => { vals[i][j] = v; });
    snap(intro[0], intro[1]);
    for (const [i, j] of order) {
      if (frames.length > 80) break;
      const r = compute(i, j, vals);
      vals[i][j] = r.v;
      cur = [i, j];
      from = r.from || [];
      snap(r.banner, r.note);
    }
    cur = null; from = [];
    if (opts.trace) path = new Set(opts.trace(vals).map(([i, j]) => i * C + j));
    snap(outro(vals)[0], outro(vals)[1]);
    return frames;
  }

  const rowMajor = (R, C, skip) => {
    const out = [];
    for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) if (!skip || !skip(i, j)) out.push([i, j]);
    return out;
  };

  function pathsViz({ m, n }) {
    return tableFill({
      R: m, C: n, rowLabels: Array.from({ length: m }, (_, i) => i), colLabels: Array.from({ length: n }, (_, j) => j),
      caption: 'routes to each junction',
      order: rowMajor(m, n),
      compute: (i, j, v) => (i === 0 || j === 0
        ? { v: 1, banner: { text: `(${i},${j}) = 1`, tone: 'idle' }, note: 'On the top row or left column there is only one way: straight along the edge.' }
        : { v: v[i - 1][j] + v[i][j - 1], from: [[i - 1, j], [i, j - 1]],
            banner: { text: `(${i},${j}) = ${v[i - 1][j]} + ${v[i][j - 1]} = ${v[i - 1][j] + v[i][j - 1]}`, tone: 'active' },
            note: 'Every route into this junction arrives from above or from the left — never both — so add the two counts.' }),
      intro: [{ text: `${m} × ${n} lattice`, tone: 'note' }, 'Count routes to every junction, row by row. Each count needs only its upper and left neighbours.'],
      outro: v => [{ text: `${v[m - 1][n - 1]} routes to the gate`, tone: 'hit' }, 'm × n cells, two additions each: O(m · n). One row of memory is enough.'],
    });
  }

  function lcsViz({ a, b }) {
    const R = a.length + 1, C = b.length + 1;
    return tableFill({
      R, C, rowLabels: ['∅', ...a], colLabels: ['∅', ...b], caption: 'L[i][j] · LCS of a[:i] and b[:j]',
      seed: [...Array.from({ length: C }, (_, j) => [0, j, 0]), ...Array.from({ length: R }, (_, i) => [i, 0, 0])],
      order: rowMajor(R, C, (i, j) => i === 0 || j === 0),
      compute: (i, j, v) => (a[i - 1] === b[j - 1]
        ? { v: v[i - 1][j - 1] + 1, from: [[i - 1, j - 1]], banner: { text: `'${a[i - 1]}' = '${b[j - 1]}' → diagonal + 1 = ${v[i - 1][j - 1] + 1}`, tone: 'hit' },
            note: 'Both letters can end the common subsequence, so extend the best answer without either of them.' }
        : { v: Math.max(v[i - 1][j], v[i][j - 1]), from: [[i - 1, j], [i, j - 1]],
            banner: { text: `'${a[i - 1]}' ≠ '${b[j - 1]}' → max(${v[i - 1][j]}, ${v[i][j - 1]}) = ${Math.max(v[i - 1][j], v[i][j - 1])}`, tone: 'active' },
            note: 'The two last letters cannot both be used: drop one of them and keep the better result.' }),
      intro: [{ text: `"${a}" vs "${b}"`, tone: 'note' }, 'Row 0 and column 0 compare against an empty string, so they are all 0.'],
      outro: v => [{ text: `longest common subsequence: ${v[R - 1][C - 1]}`, tone: 'hit' }, 'Each cell reads at most three neighbours: O(n · m).'],
      trace: v => {
        const p = [];
        for (let i = R - 1, j = C - 1; i > 0 && j > 0;) {
          if (a[i - 1] === b[j - 1]) { p.push([i, j]); i--; j--; } else if (v[i - 1][j] >= v[i][j - 1]) i--; else j--;
        }
        return p;
      },
    });
  }

  function cooldownViz({ prices }) {
    const n = prices.length;
    const vals = [[], [], []];
    let hold = -Infinity, sold = 0, rest = 0;
    const frames = [];
    const show = x => (x === -Infinity ? '−∞' : x);
    const snap = (d, banner, note) => frames.push({
      grid: table(['hold', 'sold', 'rest'], prices.map((p, i) => `d${i}:${p}`), vals.map(rw => Array.from({ length: n }, (_, k) => (k < rw.length ? rw[k] : ''))),
                  (i, j) => (j === d ? 'active' : j === d - 1 ? 'inwin' : j < d ? 'done' : 'idle'), 'best profit at the end of each day, by state'),
      banner, note,
    });
    snap(-1, { text: 'three states per day', tone: 'note' },
         'hold: own a tank. sold: sold today (so tomorrow is a cooldown). rest: own nothing and free to buy.');
    prices.forEach((p, d) => {
      const h = Math.max(hold, rest - p), s = hold + p, r = Math.max(rest, sold);
      [hold, sold, rest] = [h, s, r];
      vals[0].push(show(hold)); vals[1].push(show(sold)); vals[2].push(show(rest));
      snap(d, { text: `day ${d} (price ${p}): hold ${show(hold)}, sold ${show(sold)}, rest ${show(rest)}`, tone: 'active' },
           'hold = max(keep holding, buy from yesterday\'s REST); sold = yesterday\'s hold + price; rest = max(rest, yesterday\'s sold). Buying from "sold" is what the cooldown forbids.');
    });
    snap(n, { text: `best profit: ${Math.max(sold, rest)}`, tone: 'hit' }, 'Three numbers per day: O(n) time, O(1) space.');
    return frames;
  }

  function coin2Viz({ coins, amount }) {
    const R = coins.length + 1, C = amount + 1;
    return tableFill({
      R, C, rowLabels: ['none', ...coins.map(c => `+${c}`)], colLabels: Array.from({ length: C }, (_, a) => a),
      caption: 'ways to make each amount using the coins down to this row',
      seed: [[0, 0, 1], ...Array.from({ length: amount }, (_, a) => [0, a + 1, 0])],
      order: rowMajor(R, C, i => i === 0),
      compute: (i, a, v) => {
        const c = coins[i - 1];
        const use = a >= c ? v[i][a - c] : 0;
        return { v: v[i - 1][a] + use, from: a >= c ? [[i - 1, a], [i, a - c]] : [[i - 1, a]],
                 banner: { text: `${a} with coins ≤ row ${i}: ${v[i - 1][a]} without ${c}${a >= c ? ` + ${use} using ${c}` : ''} = ${v[i - 1][a] + use}`, tone: 'active' },
                 note: a >= c ? `Either never use coin ${c} (row above), or use it at least once (same row, ${c} to the left).`
                              : `Coin ${c} is too big for ${a}; only the combinations without it count.` };
      },
      intro: [{ text: 'one coin at a time', tone: 'note' }, 'Row "none": only amount 0 can be made (one way: no coins). Each later row adds one coin type.'],
      outro: v => [{ text: `${v[R - 1][C - 1]} combinations make ${amount}`, tone: 'hit' }, 'Fixing the coin order is what stops 1 + 2 and 2 + 1 counting twice. O(amount × coins); one row suffices.'],
    });
  }

  function targetViz({ nums, target }) {
    const S = nums.reduce((x, y) => x + y, 0);
    const sums = Array.from({ length: 2 * S + 1 }, (_, k) => k - S);
    const rows = [new Map([[0, 1]])];
    nums.forEach(x => {
      const prev = rows[rows.length - 1], next = new Map();
      for (const [s, w] of prev) { next.set(s + x, (next.get(s + x) || 0) + w); next.set(s - x, (next.get(s - x) || 0) + w); }
      rows.push(next);
    });
    const frames = [];
    for (let shown = 0; shown <= nums.length; shown++) {
      frames.push({
        grid: table(['start', ...nums.map((x, i) => `±${x}`)], sums,
          rows.map((mp, i) => sums.map(s => (i <= shown && mp.get(s) ? mp.get(s) : ''))),
          (i, j) => (i === shown && rows[i].get(sums[j]) ? (i === nums.length && sums[j] === target ? 'hit' : 'active')
                     : i < shown && rows[i].get(sums[j]) ? 'done' : 'idle'), 'ways to reach each running total'),
        banner: shown === 0 ? { text: 'start at total 0', tone: 'note' }
              : shown === nums.length ? { text: `${rows[shown].get(target) || 0} ways to reach ${target}`, tone: 'hit' }
              : { text: `after ±${nums[shown - 1]}: ${rows[shown].size} distinct totals`, tone: 'active' },
        note: shown === 0 ? 'Only the running total matters, not which signs produced it.'
            : `Every total s from the row above splits into s + ${nums[shown - 1]} and s − ${nums[shown - 1]}; counts that land on the same total add up.`,
      });
    }
    return frames;
  }

  function interleaveViz({ s1, s2, s3 }) {
    const R = s1.length + 1, C = s2.length + 1;
    const show = x => (x ? 'T' : '·');
    return tableFill({
      R, C, rowLabels: ['∅', ...s1], colLabels: ['∅', ...s2],
      caption: `ok[i][j] · s1[:i] and s2[:j] make s3[:i+j] of "${s3}"`,
      order: rowMajor(R, C),
      compute: (i, j, v) => {
        if (i === 0 && j === 0) return { v: 'T', banner: { text: 'ok[0][0] = T', tone: 'idle' }, note: 'Two empty prefixes make the empty prefix of s3.' };
        const ch = s3[i + j - 1];
        const a = i > 0 && v[i - 1][j] === 'T' && s1[i - 1] === ch, b = j > 0 && v[i][j - 1] === 'T' && s2[j - 1] === ch;
        return { v: show(a || b), from: [...(i > 0 ? [[i - 1, j]] : []), ...(j > 0 ? [[i, j - 1]] : [])],
                 banner: { text: `s3[${i + j - 1}] = '${ch}': ${a ? `from s1 '${s1[i - 1]}'` : b ? `from s2 '${s2[j - 1]}'` : 'no way'} → ${show(a || b)}`, tone: a || b ? 'hit' : 'idle' },
                 note: 'The last glyph of s3[:i+j] came from s1 (cell above must be T and the glyphs match) or from s2 (cell to the left).' };
      },
      intro: [{ text: `${s1.length} + ${s2.length} = ${s3.length} glyphs`, tone: 'note' }, 'After using i glyphs of s1 and j of s2 you are always at position i + j of s3 — so (i, j) is the whole state.'],
      outro: v => [{ text: v[R - 1][C - 1] === 'T' ? 'true — s3 is an interleaving' : 'false', tone: v[R - 1][C - 1] === 'T' ? 'hit' : 'miss' }, 'O(n · m) cells, each checking two neighbours.'],
    });
  }

  function lipViz({ matrix }) {
    const R = matrix.length, C = matrix[0].length;
    const order = [];
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) order.push([matrix[r][c], r, c]);
    order.sort((x, y) => y[0] - x[0]);
    const best = matrix.map(rw => rw.map(() => 0));
    const frames = [];
    let cur = null, path = new Set();
    const snap = (banner, note) => frames.push({
      grid: { caption: 'value · cells settle from highest to lowest (green = longest climb)',
              cells: matrix.map((rw, r) => rw.map((v, c) => cell(best[r][c] ? `${v}·${best[r][c]}` : v,
                path.has(r * C + c) ? 'hit' : cur && cur[0] === r && cur[1] === c ? 'active' : best[r][c] ? 'done' : 'idle'))) },
      banner, note,
    });
    snap({ text: 'longest climb starting at each cell', tone: 'note' },
         'A climb only goes uphill, so the answer for a cell depends only on HIGHER cells. Settle cells from highest to lowest (or memoise a DFS). "9·1" means value 9, climb length 1.');
    for (const [v, r, c] of order) {
      let b = 1;
      for (const [dr, dc] of GDIRS) {
        const nr = r + dr, nc = c + dc;
        if (inGrid(matrix, nr, nc) && matrix[nr][nc] > v) b = Math.max(b, 1 + best[nr][nc]);
      }
      best[r][c] = b;
      cur = [r, c];
      snap({ text: `(${r},${c}) value ${v}: climb ${b}`, tone: 'active' },
           b === 1 ? 'No higher neighbour: the climb is just this cell.' : `1 + the longest climb of its best higher neighbour, already known.`);
    }
    cur = null;
    let at = null, top = 0;
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) if (best[r][c] > top) { top = best[r][c]; at = [r, c]; }
    while (at) {
      path.add(at[0] * C + at[1]);
      const [r, c] = at;
      at = null;
      for (const [dr, dc] of GDIRS) {
        const nr = r + dr, nc = c + dc;
        if (inGrid(matrix, nr, nc) && matrix[nr][nc] > matrix[r][c] && best[nr][nc] === best[r][c] - 1) { at = [nr, nc]; break; }
      }
    }
    snap({ text: `longest increasing path: ${top}`, tone: 'hit' }, 'Every cell is settled once: O(m · n) after sorting (or O(m · n) with a memoised DFS).');
    return frames;
  }

  function distinctViz({ s, t: tt }) {
    const R = s.length + 1, C = tt.length + 1;
    return tableFill({
      R, C, rowLabels: ['∅', ...s], colLabels: ['∅', ...tt], caption: 'ways t[:j] appears as a subsequence of s[:i]',
      seed: [...Array.from({ length: R }, (_, i) => [i, 0, 1]), ...Array.from({ length: C - 1 }, (_, j) => [0, j + 1, 0])],
      order: rowMajor(R, C, (i, j) => i === 0 || j === 0),
      compute: (i, j, v) => (s[i - 1] === tt[j - 1]
        ? { v: v[i - 1][j] + v[i - 1][j - 1], from: [[i - 1, j], [i - 1, j - 1]],
            banner: { text: `'${s[i - 1]}' = '${tt[j - 1]}': skip ${v[i - 1][j]} + use ${v[i - 1][j - 1]} = ${v[i - 1][j] + v[i - 1][j - 1]}`, tone: 'hit' },
            note: 'This letter of s can be skipped (cell above) or used to match t\'s letter (diagonal).' }
        : { v: v[i - 1][j], from: [[i - 1, j]], banner: { text: `'${s[i - 1]}' ≠ '${tt[j - 1]}': skip it → ${v[i - 1][j]}`, tone: 'idle' },
            note: 'A non-matching letter can only be skipped.' }),
      intro: [{ text: `"${tt}" inside "${s}"`, tone: 'note' }, 'Column ∅ is all 1 (the empty string appears once in anything); row ∅ is 0 past the first cell.'],
      outro: v => [{ text: `${v[R - 1][C - 1]} distinct readings`, tone: 'hit' }, 'O(|s| · |t|). With one row, sweep j downwards so each letter of s is used at most once per reading.'],
    });
  }

  function editViz({ a, b }) {
    const R = a.length + 1, C = b.length + 1;
    return tableFill({
      R, C, rowLabels: ['∅', ...a], colLabels: ['∅', ...b], caption: 'D[i][j] · edits to turn a[:i] into b[:j]',
      seed: [...Array.from({ length: C }, (_, j) => [0, j, j]), ...Array.from({ length: R }, (_, i) => [i, 0, i])],
      order: rowMajor(R, C, (i, j) => i === 0 || j === 0),
      compute: (i, j, v) => {
        if (a[i - 1] === b[j - 1]) {
          return { v: v[i - 1][j - 1], from: [[i - 1, j - 1]], banner: { text: `'${a[i - 1]}' = '${b[j - 1]}' → free: ${v[i - 1][j - 1]}`, tone: 'hit' },
                   note: 'Equal last letters cost nothing: take the diagonal.' };
        }
        const rep = v[i - 1][j - 1], del = v[i - 1][j], ins = v[i][j - 1], m = Math.min(rep, del, ins);
        const what = m === rep ? 'replace' : m === del ? 'delete' : 'insert';
        return { v: 1 + m, from: [[i - 1, j - 1], [i - 1, j], [i, j - 1]],
                 banner: { text: `'${a[i - 1]}' ≠ '${b[j - 1]}' → 1 + min(replace ${rep}, delete ${del}, insert ${ins}) = ${1 + m}`, tone: 'active' },
                 note: `Cheapest here: ${what}. Diagonal = replace, above = delete from a, left = insert into a.` };
      },
      intro: [{ text: `"${a}" → "${b}"`, tone: 'note' }, 'Row 0: build b[:j] from nothing (j inserts). Column 0: erase a[:i] (i deletes).'],
      outro: v => [{ text: `${v[R - 1][C - 1]} edits`, tone: 'hit' }, 'Each cell reads three neighbours: O(n · m).'],
    });
  }

  function burstViz({ nums }) {
    const a = [1, ...nums, 1];
    const n = a.length;
    const order = [];
    for (let gap = 2; gap < n; gap++) for (let lo = 0; lo + gap < n; lo++) order.push([lo, lo + gap]);
    return tableFill({
      R: n, C: n, rowLabels: a.map((x, i) => `${i}:${x}`), colLabels: a.map((x, i) => `${i}:${x}`),
      caption: 'dp[lo][hi] · best coins from the balloons strictly between lo and hi',
      seed: Array.from({ length: n - 1 }, (_, i) => [i, i + 1, 0]),
      order,
      compute: (lo, hi, v) => {
        let best = -1, bk = -1;
        for (let k = lo + 1; k < hi; k++) {
          const val = a[lo] * a[k] * a[hi] + v[lo][k] + v[k][hi];
          if (val > best) { best = val; bk = k; }
        }
        return { v: best, from: [[lo, bk], [bk, hi]],
                 banner: { text: `(${lo},${hi}): last to burst = ${bk} → ${a[lo]}·${a[bk]}·${a[hi]} + ${v[lo][bk]} + ${v[bk][hi]} = ${best}`, tone: 'active' },
                 note: `If balloon ${bk} bursts LAST between walls ${lo} and ${hi}, its neighbours at that moment are exactly ${lo} and ${hi}, and the two sides are independent.` };
      },
      intro: [{ text: 'pad with 1 at both ends', tone: 'note' }, 'Fill intervals from narrow to wide. For each, try every balloon as the last one to burst inside it.'],
      outro: v => [{ text: `maximum coins: ${v[0][n - 1]}`, tone: 'hit' }, 'O(n²) intervals × O(n) choices of the last balloon = O(n³).'],
    });
  }

  function regexViz({ s, p }) {
    const R = s.length + 1, C = p.length + 1;
    const order = [];
    // A '*' column is never read on its own (it is handled with the letter before it), so skip it.
    for (let i = R - 1; i >= 0; i--) for (let j = C - 2; j >= 0; j--) if (p[j] !== '*') order.push([i, j]);
    const show = x => (x ? 'T' : '·');
    return tableFill({
      R, C, rowLabels: [...s, '∅'], colLabels: [...p, '∅'], caption: 'ok[i][j] · s[i:] matches p[j:]',
      seed: [[R - 1, C - 1, 'T'], ...Array.from({ length: R - 1 }, (_, i) => [i, C - 1, '·'])],
      order,
      compute: (i, j, v) => {
        const first = i < s.length && (p[j] === s[i] || p[j] === '.');
        if (j + 1 < p.length && p[j + 1] === '*') {
          const zero = v[i][j + 2] === 'T', more = first && v[i + 1][j] === 'T';
          return { v: show(zero || more), from: [[i, j + 2], ...(i + 1 < R ? [[i + 1, j]] : [])],
                   banner: { text: `"${p[j]}*" at s[${i}:]: zero copies ${show(zero)}, one more ${show(more)} → ${show(zero || more)}`, tone: zero || more ? 'hit' : 'idle' },
                   note: 'A star may match nothing (skip "x*") or, if x matches s[i], eat one letter and stay on the same "x*".' };
        }
        const ok = first && i + 1 < R && v[i + 1][j + 1] === 'T';
        return { v: show(ok), from: i + 1 < R ? [[i + 1, j + 1]] : [],
                 banner: { text: `'${p[j]}' vs ${i < s.length ? `'${s[i]}'` : 'end'} → ${show(ok)}`, tone: ok ? 'hit' : 'idle' },
                 note: 'A plain letter or dot must match the next letter of s, then both move on (diagonal).' };
      },
      intro: [{ text: `"${s}" against "${p}"`, tone: 'note' }, 'Fill from the bottom-right: an empty pattern matches only the empty string.'],
      outro: v => [{ text: v[0][0] === 'T' ? 'match' : 'no match', tone: v[0][0] === 'T' ? 'hit' : 'miss' }, 'O(|s| · |p|) cells, each O(1).'],
    });
  }

  /* ======================================================= greedy (Ch15)
     One left-to-right pass each; the frame shows the single number (or two)
     the greedy keeps, and why it never needs to look back. */

  function greedyPattern(input) {
    switch (input.mode) {
      case 'kadane': return kadaneViz(input);
      case 'jump': return jumpViz(input);
      case 'jump2': return jump2Viz(input);
      case 'gas': return gasViz(input);
      case 'hand': return handViz(input);
      case 'triplets': return tripletsViz(input);
      case 'labels': return labelsViz(input);
      case 'parens': return parensViz(input);
      default: return [];
    }
  }

  function kadaneViz({ nums }) {
    let cur = nums[0], best = nums[0], lo = 0, bestLo = 0, bestHi = 0;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k >= bestLo && k <= bestHi && i >= nums.length ? 'hit' : k === i ? 'active' : k >= lo && k < i ? 'inwin' : 'idle')), 'daily balance'),
      window: i < nums.length ? { lo, hi: i } : { lo: bestLo, hi: bestHi },
      pointers: i < nums.length ? [{ i, label: 'i' }] : [],
      side: { title: 'running', entries: [{ k: 'best ending here', v: cur, tone: 'inwin' }, { k: 'best overall', v: best, tone: 'hit' }] },
      banner, note,
    });
    snap(0, { text: `start: ${nums[0]}`, tone: 'note' }, 'The window is the best stretch ENDING at i. Best overall is kept separately.');
    for (let i = 1; i < nums.length; i++) {
      const x = nums[i];
      if (cur + x < x) { cur = x; lo = i; } else cur += x;
      if (cur > best) { best = cur; bestLo = lo; bestHi = i; }
      snap(i, cur === x && lo === i ? { text: `${x}: start over here (old run was negative)`, tone: 'miss' }
                                     : { text: `${x}: extend → ${cur}`, tone: 'active' },
           lo === i ? 'Everything before had a negative total — carrying it would only lower whatever comes next. Drop it.'
                    : `Best stretch ending here: ${cur}. Best anywhere so far: ${best}.`);
    }
    snap(nums.length, { text: `best stretch: ${best}`, tone: 'hit' }, 'One pass, two numbers: O(n) time, O(1) space.');
    return frames;
  }

  function jumpViz({ nums }) {
    let reach = 0;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === i ? 'active' : k <= reach ? 'inwin' : 'idle')), 'max hop from each depot'),
      window: { lo: 0, hi: Math.min(reach, nums.length - 1) },
      pointers: [{ i: Math.min(i, nums.length - 1), label: 'i' }, ...(reach < nums.length ? [{ i: reach, label: 'reach', tone: 'cyan' }] : [])],
      banner, note,
    });
    snap(0, { text: 'frontier = depot 0', tone: 'note' }, 'Track only the farthest depot reachable so far. Every depot inside the frontier is reachable somehow.');
    for (let i = 0; i < nums.length; i++) {
      if (i > reach) {
        snap(i, { text: `depot ${i} is beyond the frontier → false`, tone: 'miss' }, 'Nothing reachable can hop this far.');
        return frames;
      }
      const old = reach;
      reach = Math.max(reach, i + nums[i]);
      snap(i, reach > old ? { text: `depot ${i}: frontier ${old} → ${reach}`, tone: 'active' } : { text: `depot ${i}: frontier stays ${reach}`, tone: 'idle' },
           nums[i] === 0 ? 'A dry depot — harmless as long as the frontier is already past it.' : `From here the crawler can reach ${i + nums[i]}.`);
      if (reach >= nums.length - 1) {
        snap(i, { text: 'last depot inside the frontier → true', tone: 'hit' }, 'O(n), one pass; no route is ever reconstructed.');
        return frames;
      }
    }
    return frames;
  }

  function jump2Viz({ nums }) {
    const frames = [];
    let l = 0, r = 0, jumps = 0;
    const snap = (banner, note, far) => frames.push({
      row: row(nums.map((v, k) => cell(v, k >= l && k <= r ? 'inwin' : far != null && k > r && k <= far ? 'note' : k < l ? 'done' : 'idle')), 'max hop'),
      window: { lo: l, hi: Math.min(r, nums.length - 1) },
      side: { title: 'hops', entries: [{ k: 'hops so far', v: jumps, tone: 'hit' }] },
      banner, note,
    });
    snap({ text: 'hop 0 covers depot 0', tone: 'note' }, 'BFS without a queue: every depot reachable in k hops forms one contiguous window.');
    while (r < nums.length - 1) {
      let far = r;
      for (let i = l; i <= r; i++) far = Math.max(far, i + nums[i]);
      snap({ text: `from window [${l}, ${r}] the next hop can reach ${far}`, tone: 'active' }, 'The farthest i + nums[i] over the whole window is where the next window ends.', far);
      l = r + 1; r = far; jumps++;
      snap({ text: `hop ${jumps}: window [${l}, ${Math.min(r, nums.length - 1)}]`, tone: 'inwin' }, `Every depot in this window can be reached in exactly ${jumps} hop${jumps === 1 ? '' : 's'}.`);
    }
    snap({ text: `last depot reached in ${jumps} hops`, tone: 'hit' }, 'Each depot is scanned once: O(n).');
    return frames;
  }

  function gasViz({ gas, cost }) {
    const n = gas.length;
    const total = gas.reduce((a, b) => a + b, 0) - cost.reduce((a, b) => a + b, 0);
    let tank = 0, start = 0;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(gas.map((g, k) => cell(g, k === i ? 'active' : k >= start && k < i ? 'inwin' : k < start ? 'done' : 'idle')), 'oxygen at habitat'),
      row2: row(cost.map((c, k) => cell(c, k === i ? 'active' : 'idle')), 'cost to the next habitat'),
      pointers: [{ i: Math.min(start, n - 1), label: 'start', tone: 'cyan' }],
      side: { title: 'tank', entries: [{ k: 'tank', v: tank, tone: tank < 0 ? 'miss' : 'inwin' }, { k: 'total surplus', v: total, tone: total < 0 ? 'miss' : 'hit' }] },
      banner, note,
    });
    snap(-1, total < 0 ? { text: `total ${total} < 0 → no start works`, tone: 'miss' } : { text: `total surplus ${total} ≥ 0 — some start works`, tone: 'note' },
         'If the whole ring holds less oxygen than it burns, nobody can loop. Otherwise exactly one start works.');
    if (total < 0) return frames;
    for (let i = 0; i < n; i++) {
      tank += gas[i] - cost[i];
      if (tank < 0) {
        snap(i, { text: `ran dry leaving ${i} → next candidate ${i + 1}`, tone: 'miss' },
             start === i ? `Starting at ${i} itself runs dry on the first drive.`
                         : `Every habitat from ${start} to ${i} reaches ${i} with no more oxygen than this run had, so none of them can start the loop either.`);
        start = i + 1; tank = 0;
      } else {
        snap(i, { text: `habitat ${i}: tank ${tank}`, tone: 'active' }, `+${gas[i]} − ${cost[i]}.`);
      }
    }
    snap(n, { text: `start at habitat ${start}`, tone: 'hit' }, 'One pass. The total check covers the wrap-around part of the loop: O(n), O(1) space.');
    return frames;
  }

  function handViz({ hand, k }) {
    const counts = new Map();
    hand.forEach(h => counts.set(h, (counts.get(h) || 0) + 1));
    const keys = [...counts.keys()].sort((a, b) => a - b);
    const groups = [];
    const frames = [];
    const snap = (focus, banner, note) => frames.push({
      row: row(keys.map(v => cell(`${v}×${counts.get(v)}`, focus.includes(v) ? 'active' : counts.get(v) === 0 ? 'done' : 'idle')), 'value × copies left'),
      side: { title: `crews · ${groups.length}`, entries: groups.map(g => ({ k: `[${g.join(',')}]`, tone: 'hit' })) },
      banner, note,
    });
    snap([], { text: `${hand.length} cards, groups of ${k}`, tone: 'note' }, 'The smallest card left can only START a group — nothing smaller remains to come before it.');
    for (const v of keys) {
      while (counts.get(v) > 0) {
        const run = Array.from({ length: k }, (_, i) => v + i);
        const missing = run.find(w => !(counts.get(w) > 0));
        if (missing !== undefined) {
          snap(run, { text: `group from ${v} needs ${missing} — none left → false`, tone: 'miss' }, 'The forced group cannot be completed.');
          return frames;
        }
        run.forEach(w => counts.set(w, counts.get(w) - 1));
        groups.push(run);
        snap(run, { text: `crew [${run.join(', ')}]`, tone: 'hit' }, `${v} is the smallest card left, so its group is forced: ${run.join(', ')}.`);
      }
    }
    snap([], { text: `all cards grouped → true`, tone: 'hit' }, 'Sorted distinct values, each handled once with its count: O(n log n).');
    return frames;
  }

  function tripletsViz({ triplets, target }) {
    const found = [false, false, false];
    const frames = [];
    const verdict = [];
    const snap = (i, banner, note) => frames.push({
      grid: { caption: `triplets · target [${target.join(', ')}]`,
              cells: triplets.map((tr, r) => tr.map((v, c) => cell(v, r === i ? (verdict[r] === 'bad' && v > target[c] ? 'miss' : 'active')
                : verdict[r] === 'bad' ? 'done' : verdict[r] === 'ok' && v === target[c] ? 'hit' : 'idle'))) },
      row: row(target.map((v, c) => cell(v, found[c] ? 'hit' : 'idle')), 'target positions covered'),
      banner, note,
    });
    snap(-1, { text: 'merging only ever raises values', tone: 'note' }, 'So a triplet that overshoots the target anywhere can never be used.');
    triplets.forEach((tr, i) => {
      if (tr.some((v, c) => v > target[c])) {
        verdict[i] = 'bad';
        snap(i, { text: `[${tr.join(',')}] overshoots — discard`, tone: 'miss' }, 'Merging it in would leave a value above the target that nothing can lower.');
      } else {
        verdict[i] = 'ok';
        tr.forEach((v, c) => { if (v === target[c]) found[c] = true; });
        snap(i, { text: `[${tr.join(',')}] is safe — merge it`, tone: 'hit' }, 'Every value is ≤ the target; matching positions are now covered.');
      }
    });
    const ok = found.every(Boolean);
    snap(-1, ok ? { text: 'all three positions covered → true', tone: 'hit' } : { text: 'some position never reached → false', tone: 'miss' }, 'One pass over the triplets: O(n).');
    return frames;
  }

  function labelsViz({ s }) {
    const last = {};
    [...s].forEach((c, i) => { last[c] = i; });
    const parts = [];
    let start = 0, end = 0;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row([...s].map((c, k) => cell(c, k === i ? 'active' : k >= start && k <= end && i >= 0 ? 'inwin' : k < start ? 'done' : 'idle')), 'corridor'),
      window: i >= 0 ? { lo: start, hi: end } : null,
      pointers: i >= 0 ? [{ i, label: 'i' }, { i: end, label: 'end', tone: 'cyan' }] : [],
      side: { title: 'zones', entries: parts.map(p => ({ k: p, tone: 'hit' })) },
      banner, note,
    });
    snap(-1, { text: 'last position of each family recorded', tone: 'note' }, 'A zone can close only when every family in it has had its last habitat.');
    [...s].forEach((c, i) => {
      const old = end;
      end = Math.max(end, last[c]);
      if (i === end) {
        parts.push(end - start + 1);
        snap(i, { text: `close a zone of ${end - start + 1}`, tone: 'hit' }, 'Every family seen in this zone ends by here.');
        start = i + 1;
      } else {
        snap(i, end > old ? { text: `'${c}' last appears at ${last[c]} → zone extends to ${end}`, tone: 'active' } : { text: `'${c}': zone still ends at ${end}`, tone: 'idle' },
             'The zone must reach the farthest last-position of any family inside it.');
      }
    });
    snap(-1, { text: `zones: [${parts.join(', ')}]`, tone: 'hit' }, 'Two passes over the string: O(n).');
    return frames;
  }

  function parensViz({ s }) {
    let lo = 0, hi = 0;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row([...s].map((c, k) => cell(c, k === i ? 'active' : k < i ? 'done' : 'idle')), 'airlock log'),
      pointers: i >= 0 && i < s.length ? [{ i, label: 'i' }] : [],
      side: { title: 'people outside', entries: [{ k: 'fewest possible', v: lo, tone: 'inwin' }, { k: 'most possible', v: hi, tone: 'note' }] },
      banner, note,
    });
    snap(-1, { text: 'track the range of possible counts', tone: 'note' }, "lo treats each '*' as an entry back in where it can; hi treats it as an exit.");
    for (let i = 0; i < s.length; i++) {
      const c = s[i];
      if (c === '(') { lo++; hi++; } else if (c === ')') { lo--; hi--; } else { lo--; hi++; }
      if (hi < 0) {
        snap(i, { text: 'more returns than could possibly have gone out → false', tone: 'miss' }, 'Even reading every * as an exit cannot cover this return.');
        return frames;
      }
      const clamped = lo < 0;
      lo = Math.max(lo, 0);
      snap(i, { text: `'${c}': between ${lo} and ${hi} outside`, tone: 'active' },
           clamped ? 'lo went negative — a negative count is not a real option, so clamp it to 0.' : c === '*' ? 'A * widens the range both ways.' : 'A plain entry moves both bounds together.');
    }
    snap(s.length, lo === 0 ? { text: 'zero is possible at the end → consistent', tone: 'hit' } : { text: `at least ${lo} never came back → inconsistent`, tone: 'miss' },
         'One pass, two counters: O(n) time, O(1) space.');
    return frames;
  }

  /* ===================================================== intervals (Ch16)
     Bars on a number line. Each mode sorts (or sweeps) and shows the one
     comparison that decides every step. */

  function intervalsPattern(input) {
    switch (input.mode) {
      case 'insert': return insertViz(input);
      case 'merge': return mergeViz(input);
      case 'erase': return eraseViz(input);
      case 'rooms': return roomsViz(input);
      case 'rooms2': return rooms2Viz(input);
      case 'query': return queryViz(input);
      default: return [];
    }
  }

  const span = ivs => {
    const lo = Math.min(...ivs.map(v => v[0])), hi = Math.max(...ivs.map(v => v[1]));
    return { lo, hi: hi === lo ? lo + 1 : hi };
  };
  const ivLabel = ([a, b]) => `[${a},${b}]`;

  function insertViz({ intervals, new: nw }) {
    const { lo, hi } = span([...intervals, nw]);
    let [a, b] = nw;
    const state = intervals.map(() => 'idle');
    const out = [];
    const frames = [];
    const snap = (banner, note, fin) => frames.push({
      timeline: { caption: 'schedule (top) · new window (bottom)', lo, hi,
                  bars: fin ? out.map(iv => ({ a: iv[0], b: iv[1], label: ivLabel(iv), state: 'hit' }))
                            : [...intervals.map((iv, i) => ({ a: iv[0], b: iv[1], label: ivLabel(iv), state: state[i] })),
                               { a, b, label: `new ${ivLabel([a, b])}`, state: 'active' }] },
      banner, note,
    });
    snap({ text: `insert ${ivLabel(nw)}`, tone: 'note' }, 'Three runs: windows entirely before the new one, windows overlapping it, windows entirely after.');
    let i = 0;
    while (i < intervals.length && intervals[i][1] < a) {
      state[i] = 'done'; out.push(intervals[i]);
      snap({ text: `${ivLabel(intervals[i])} ends before ${a} — keep as is`, tone: 'idle' }, 'It ends before the new window starts: copy it.');
      i++;
    }
    while (i < intervals.length && intervals[i][0] <= b) {
      a = Math.min(a, intervals[i][0]); b = Math.max(b, intervals[i][1]);
      state[i] = 'miss';
      snap({ text: `${ivLabel(intervals[i])} overlaps → new window grows to ${ivLabel([a, b])}`, tone: 'active' },
           'It starts no later than the new window ends (touching counts), so absorb it.');
      i++;
    }
    out.push([a, b]);
    while (i < intervals.length) {
      state[i] = 'done'; out.push(intervals[i]);
      snap({ text: `${ivLabel(intervals[i])} starts after ${b} — keep as is`, tone: 'idle' }, 'Everything from here on is untouched.');
      i++;
    }
    snap({ text: `result: ${out.map(ivLabel).join(' ')}`, tone: 'hit' }, 'One pass, no sorting: the input was already sorted. O(n).', true);
    return frames;
  }

  function mergeViz({ intervals }) {
    const { lo, hi } = span(intervals);
    const sorted = intervals.map(v => v.slice()).sort((x, y) => x[0] - y[0]);
    const out = [];
    const frames = [];
    const snap = (cur, banner, note, list) => frames.push({
      timeline: { caption: list === 'raw' ? 'raw predictions' : 'sorted by start (top) · merged (bottom)', lo, hi,
                  bars: list === 'raw' ? intervals.map(v => ({ a: v[0], b: v[1], label: ivLabel(v), state: 'idle' }))
                                       : [...sorted.map((v, i) => ({ a: v[0], b: v[1], label: ivLabel(v), state: i === cur ? 'active' : i < cur ? 'done' : 'idle' })),
                                          ...out.map((v, k) => ({ a: v[0], b: v[1], label: ivLabel(v), state: 'hit', lane: sorted.length + k }))] },
      banner, note,
    });
    snap(-1, { text: `${intervals.length} windows, unsorted`, tone: 'note' }, 'Overlapping windows can be anywhere in the list. Sort by start first.', 'raw');
    snap(-1, { text: 'sorted by start', tone: 'note' }, 'Now any window that overlaps the current merged block comes right after it.');
    sorted.forEach((v, i) => {
      if (out.length && v[0] <= out[out.length - 1][1]) {
        out[out.length - 1][1] = Math.max(out[out.length - 1][1], v[1]);
        snap(i, { text: `${ivLabel(v)} overlaps → block ${ivLabel(out[out.length - 1])}`, tone: 'active' }, 'It starts before the current block ends: extend the block.');
      } else {
        out.push(v.slice());
        snap(i, { text: `${ivLabel(v)} starts a new block`, tone: 'inwin' }, 'It starts after the current block ends — no later window can bridge the gap.');
      }
    });
    snap(sorted.length, { text: `${out.length} merged windows`, tone: 'hit' }, 'O(n log n) for the sort, O(n) for the sweep.');
    return frames;
  }

  function eraseViz({ intervals }) {
    const { lo, hi } = span(intervals);
    const sorted = intervals.map(v => v.slice()).sort((x, y) => x[1] - y[1]);
    const state = sorted.map(() => 'idle');
    let end = -Infinity, removed = 0;
    const frames = [];
    const snap = (banner, note) => frames.push({
      timeline: { caption: 'requests sorted by END time', lo, hi,
                  bars: sorted.map((v, i) => ({ a: v[0], b: v[1], label: ivLabel(v), state: state[i] })),
                  marks: end > -Infinity ? [{ x: end, label: 'last kept ends', tone: 'hit' }] : [] },
      side: { title: 'cancelled', entries: [{ k: 'cancelled', v: removed, tone: removed ? 'miss' : 'idle' }] },
      banner, note,
    });
    snap({ text: 'keep whatever ends earliest', tone: 'note' }, 'The request that ends first leaves the most room for the rest — so take it, then repeat.');
    sorted.forEach((v, i) => {
      if (v[0] >= end) {
        state[i] = 'hit'; end = v[1];
        snap({ text: `keep ${ivLabel(v)}`, tone: 'hit' }, 'It starts at or after the last kept request ends.');
      } else {
        state[i] = 'miss'; removed++;
        snap({ text: `cancel ${ivLabel(v)} — overlaps the last kept`, tone: 'miss' }, 'It ends no earlier than the one we kept, so keeping the earlier-ending one can only be better.');
      }
    });
    snap({ text: `cancel ${removed}`, tone: 'hit' }, 'Sort by end, one sweep: O(n log n).');
    return frames;
  }

  function roomsViz({ intervals }) {
    const { lo, hi } = span(intervals);
    const sorted = intervals.map(v => v.slice()).sort((x, y) => x[0] - y[0]);
    const frames = [];
    const snap = (cur, bad, banner, note) => frames.push({
      timeline: { caption: 'bookings sorted by start', lo, hi,
                  bars: sorted.map((v, i) => ({ a: v[0], b: v[1], label: ivLabel(v), state: bad && (i === cur || i === cur - 1) ? 'miss' : i === cur ? 'active' : i < cur ? 'done' : 'idle' })) },
      banner, note,
    });
    snap(-1, false, { text: 'sort by start', tone: 'note' }, 'After sorting, a booking can only clash with the one right before it.');
    for (let i = 1; i < sorted.length; i++) {
      if (sorted[i][0] < sorted[i - 1][1]) {
        snap(i, true, { text: `${ivLabel(sorted[i])} starts before ${ivLabel(sorted[i - 1])} ends → false`, tone: 'miss' }, 'One dish cannot serve both.');
        return frames;
      }
      snap(i, false, { text: `${ivLabel(sorted[i])} starts after the previous ends`, tone: 'idle' }, 'Equal is fine: one ends as the next begins.');
    }
    snap(sorted.length, false, { text: 'no clashes → true', tone: 'hit' }, 'O(n log n).');
    return frames;
  }

  function rooms2Viz({ intervals }) {
    const { lo, hi } = span(intervals);
    const sorted = intervals.map(v => v.slice()).sort((x, y) => x[0] - y[0]);
    const roomEnd = [];          // end time per room
    const lane = sorted.map(() => -1);
    const frames = [];
    const snap = (cur, banner, note) => frames.push({
      timeline: { caption: 'one lane per dish', lo, hi,
                  bars: sorted.map((v, i) => (lane[i] >= 0 ? { a: v[0], b: v[1], label: ivLabel(v), state: i === cur ? 'active' : 'hit', lane: lane[i] } : null)).filter(Boolean),
                  marks: cur >= 0 && cur < sorted.length ? [{ x: sorted[cur][0], label: `t=${sorted[cur][0]}`, tone: 'active' }] : [] },
      side: { title: `dishes · ${roomEnd.length}`, entries: roomEnd.map((e, k) => ({ k: `dish ${k + 1}`, v: `free at ${e}`, tone: 'idle' })) },
      banner, note,
    });
    snap(-1, { text: 'process bookings by start time', tone: 'note' }, 'Reuse the dish that frees up soonest, if it is free in time; otherwise build a new one. A min-heap of end times finds that dish.');
    sorted.forEach((v, i) => {
      let k = -1, soonest = Infinity;
      roomEnd.forEach((e, j) => { if (e < soonest) { soonest = e; k = j; } });
      if (k >= 0 && soonest <= v[0]) {
        roomEnd[k] = v[1]; lane[i] = k;
        snap(i, { text: `${ivLabel(v)} reuses dish ${k + 1} (free at ${soonest})`, tone: 'hit' }, 'The soonest-free dish is free by the time this booking starts.');
      } else {
        roomEnd.push(v[1]); lane[i] = roomEnd.length - 1;
        snap(i, { text: `${ivLabel(v)} needs a new dish → ${roomEnd.length}`, tone: 'active' }, k < 0 ? 'No dishes yet.' : `Even the soonest-free dish is busy until ${soonest}.`);
      }
    });
    snap(sorted.length, { text: `${roomEnd.length} dishes`, tone: 'hit' }, 'Sort plus a heap: O(n log n).');
    return frames;
  }

  function queryViz({ intervals, queries }) {
    const { lo, hi } = span([...intervals, ...queries.map(q => [q, q])]);
    const ivs = intervals.map(v => v.slice()).sort((x, y) => x[0] - y[0]);
    const order = queries.map((q, j) => j).sort((x, y) => queries[x] - queries[y]);
    const ans = queries.map(() => null);
    let heap = [], i = 0;
    const gone = new Set(), inHeap = new Set();
    const frames = [];
    const snap = (q, best, banner, note) => frames.push({
      timeline: { caption: 'windows sorted by start · dashed line = current query', lo, hi,
                  bars: ivs.map((v, k) => ({ a: v[0], b: v[1], label: `${ivLabel(v)} w${v[1] - v[0] + 1}`,
                    state: k === best ? 'hit' : gone.has(k) ? 'done' : inHeap.has(k) ? 'inwin' : 'idle' })),
                  marks: q != null ? [{ x: q, label: `q=${q}`, tone: 'active' }] : [] },
      side: { title: 'heap (width, ends)', entries: heap.slice().sort((x, y) => x[0] - y[0]).map(([w, e]) => ({ k: `(${w}, ${e})`, tone: 'idle' })) },
      row: row(queries.map((qq, j) => cell(ans[j] == null ? '?' : ans[j], ans[j] == null ? 'idle' : ans[j] < 0 ? 'miss' : 'hit')), 'answers in original query order'),
      banner, note,
    });
    snap(null, -1, { text: 'answer queries smallest first', tone: 'note' }, 'Sort windows by start and queries by value, then sweep left to right with a min-heap of started windows keyed by width.');
    for (const j of order) {
      const q = queries[j];
      while (i < ivs.length && ivs[i][0] <= q) { heap.push([ivs[i][1] - ivs[i][0] + 1, ivs[i][1], i]); inHeap.add(i); i++; }
      heap.sort((x, y) => x[0] - y[0]);
      while (heap.length && heap[0][1] < q) { gone.add(heap[0][2]); inHeap.delete(heap[0][2]); heap.shift(); }
      ans[j] = heap.length ? heap[0][0] : -1;
      snap(q, heap.length ? heap[0][2] : -1, heap.length ? { text: `q=${q}: narrowest open window has width ${heap[0][0]}`, tone: 'hit' } : { text: `q=${q}: no window contains it → -1`, tone: 'miss' },
           'Windows that started are pushed; windows that ended before q are popped from the top — they can never contain a later query either.');
    }
    snap(null, -1, { text: `answers: [${ans.join(', ')}]`, tone: 'hit' }, 'Each window is pushed and popped at most once: O((n + q) log n).');
    return frames;
  }

  /* ==================================================== math & geometry (Ch17) */

  function geometryPattern(input) {
    switch (input.mode) {
      case 'rotate': return rotateViz(input);
      case 'spiral': return spiralViz(input);
      case 'zeroes': return zeroesViz(input);
      case 'happy': return happyViz(input);
      case 'plusone': return plusOneViz(input);
      case 'pow': return powViz(input);
      case 'multiply': return multiplyViz(input);
      case 'squares': return squaresViz(input);
      default: return [];
    }
  }

  function rotateViz({ matrix }) {
    const n = matrix.length;
    const m = matrix.map(r => r.slice());
    const frames = [];
    const snap = (hot, banner, note) => frames.push({
      grid: { caption: 'image buffer (rotated in place)', cells: m.map((r, i) => r.map((v, j) => cell(v, hot.some(([a, b]) => a === i && b === j) ? 'active' : 'idle'))) },
      banner, note,
    });
    snap([], { text: 'clockwise = transpose, then reverse each row', tone: 'note' }, 'Both steps only swap pairs of cells, so no second matrix is needed.');
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      [m[i][j], m[j][i]] = [m[j][i], m[i][j]];
      snap([[i, j], [j, i]], { text: `transpose: swap (${i},${j}) ↔ (${j},${i})`, tone: 'active' }, 'Mirror across the main diagonal.');
    }
    snap([], { text: 'transposed', tone: 'inwin' }, 'Rows have become columns. Now reverse each row.');
    for (let i = 0; i < n; i++) {
      m[i].reverse();
      snap(m[i].map((_, j) => [i, j]), { text: `reverse row ${i}`, tone: 'active' }, 'Reversing rows (not columns) makes the turn clockwise.');
    }
    snap([], { text: 'rotated 90° clockwise', tone: 'hit' }, 'O(n²) time, O(1) extra space.');
    return frames;
  }

  function spiralViz({ matrix }) {
    const R = matrix.length, C = matrix[0].length;
    const order = [];
    let top = 0, bot = R - 1, left = 0, right = C - 1;
    while (top <= bot && left <= right) {
      for (let c = left; c <= right; c++) order.push([top, c]);
      for (let r = top + 1; r <= bot; r++) order.push([r, right]);
      if (top < bot) for (let c = right - 1; c >= left; c--) order.push([bot, c]);
      if (left < right) for (let r = bot - 1; r > top; r--) order.push([r, left]);
      top++; bot--; left++; right--;
    }
    const frames = [];
    order.forEach((_, k) => {
      const done = new Set(order.slice(0, k + 1).map(([r, c]) => r * C + c));
      const [r, c] = order[k];
      frames.push({
        grid: { caption: 'readings', cells: matrix.map((rw, i) => rw.map((v, j) => cell(v, i === r && j === c ? 'active' : done.has(i * C + j) ? 'inwin' : 'idle'))) },
        row: row(order.slice(0, k + 1).map(([i, j]) => cell(matrix[i][j], 'hit')), 'collected'),
        banner: { text: `step ${k + 1}: (${r},${c})`, tone: 'active' },
        note: 'Top row → right column → bottom row (only if it is a different row) → left column (only if a different column), then shrink all four boundaries.',
      });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: `${order.length} readings, each once`, tone: 'hit' }, note: 'O(m · n).' });
    return frames;
  }

  function zeroesViz({ matrix }) {
    const R = matrix.length, C = matrix[0].length;
    const m = matrix.map(r => r.slice());
    const rows = new Set(), cols = new Set();
    const frames = [];
    const snap = (banner, note, phase) => frames.push({
      grid: { caption: 'detector grid', cells: m.map((r, i) => r.map((v, j) => cell(v,
        phase === 'mark' && matrix[i][j] === 0 ? 'miss' : phase === 'mark' && (rows.has(i) || cols.has(j)) ? 'note'
        : v === 0 ? 'done' : 'idle'))) },
      side: { title: 'marked', entries: [{ k: 'rows', v: [...rows].sort().join(',') || '—', tone: 'note' }, { k: 'cols', v: [...cols].sort().join(',') || '—', tone: 'note' }] },
      banner, note,
    });
    snap({ text: 'pass 1: record, do not zero yet', tone: 'note' }, 'Zeroing during the scan would make the new zeros look like original ones.', 'mark');
    for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) if (matrix[i][j] === 0) {
      rows.add(i); cols.add(j);
      snap({ text: `zero at (${i},${j}) → mark row ${i}, column ${j}`, tone: 'miss' }, 'Only the marks change in this pass.', 'mark');
    }
    for (let i = 0; i < R; i++) for (let j = 0; j < C; j++) if (rows.has(i) || cols.has(j)) m[i][j] = 0;
    snap({ text: 'pass 2: zero every marked row and column', tone: 'hit' },
         'O(m · n) time. For O(1) space, keep these marks in the first row and first column themselves.', 'done');
    return frames;
  }

  function happyViz({ n }) {
    const next = v => String(v).split('').reduce((s, d) => s + d * d, 0);
    const seq = [n];
    const seen = new Set([n]);
    const frames = [];
    const snap = (banner, note, tone) => frames.push({
      row: row(seq.map((v, i) => cell(v, i === seq.length - 1 ? tone : 'done')), 'sum of squared digits, repeated'),
      side: { title: 'seen', entries: [...seen].map(k => ({ k, tone: 'idle' })) },
      banner, note,
    });
    snap({ text: `start at ${n}`, tone: 'note' }, 'Keep going until 1 appears or a value repeats — do not stop at a single digit.', 'active');
    let v = n;
    while (v !== 1 && seq.length < 30) {
      const w = next(v);
      const digits = String(v).split('').map(d => `${d}²`).join(' + ');
      if (seen.has(w)) {
        seq.push(w);
        snap({ text: `${w} seen before → cycle, not happy`, tone: 'miss' }, 'The sequence will repeat forever without reaching 1.', 'miss');
        return frames;
      }
      seq.push(w); seen.add(w); v = w;
      snap({ text: `${digits} = ${w}`, tone: w === 1 ? 'hit' : 'active' },
           w < 10 && w !== 1 ? `A single digit that is not 1 — keep going anyway: ${w} is not the end.` : 'A new value: remember it.', w === 1 ? 'hit' : 'active');
    }
    snap({ text: `reached 1 → happy`, tone: 'hit' }, 'Each step shrinks large numbers fast, so the sequence is short. Floyd\'s two pointers avoid the set entirely.', 'hit');
    return frames;
  }

  function plusOneViz({ digits }) {
    const d = digits.slice();
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(d.map((v, k) => cell(v, k === i ? 'active' : k > i ? 'inwin' : 'idle')), 'digits'),
      pointers: i >= 0 && i < d.length ? [{ i, label: 'i' }] : [],
      banner, note,
    });
    snap(d.length, { text: 'add one at the last digit', tone: 'note' }, 'No conversion to a number: a 100-digit counter does not fit in a long.');
    for (let i = d.length - 1; i >= 0; i--) {
      if (d[i] < 9) {
        d[i]++;
        snap(i, { text: `digit ${i} becomes ${d[i]} — no carry, done`, tone: 'hit' }, 'Everything to the left is unchanged.');
        return frames;
      }
      d[i] = 0;
      snap(i, { text: `9 + 1 = 10 → write 0, carry left`, tone: 'active' }, 'The carry moves one digit to the left.');
    }
    d.unshift(1);
    snap(0, { text: 'every digit was 9 → prepend 1', tone: 'hit' }, 'The number grew a digit. O(n).');
    return frames;
  }

  function powViz({ x, n }) {
    const bits = n.toString(2).split('').reverse();
    let base = x, result = 1, e = n;
    const frames = [];
    const snap = (k, banner, note) => frames.push({
      row: row(bits.map((b, i) => cell(b, i === k ? (b === '1' ? 'hit' : 'active') : i < k ? 'done' : 'idle')), `bits of ${n} (lowest first)`),
      side: { title: 'state', entries: [{ k: 'x^(2^k)', v: base, tone: 'inwin' }, { k: 'result', v: result, tone: 'hit' }, { k: 'remaining', v: e, tone: 'idle' }] },
      banner, note,
    });
    snap(-1, { text: `${x}^${n} by repeated squaring`, tone: 'note' }, `Write ${n} in binary. Each bit is one squaring; only the 1-bits multiply into the result.`);
    for (let k = 0; e > 0; k++) {
      if (e & 1) result *= base;
      snap(k, (e & 1) ? { text: `bit ${k} is 1: result × ${base} = ${result}`, tone: 'hit' } : { text: `bit ${k} is 0: skip`, tone: 'idle' },
           `Then square the base: ${base} → ${base * base}.`);
      base *= base; e = Math.floor(e / 2);
    }
    snap(bits.length, { text: `${x}^${n} = ${result}`, tone: 'hit' }, `${bits.length} squarings instead of ${n} multiplications: O(log n). For negative n, use 1/x and |n| (in a long).`);
    return frames;
  }

  function multiplyViz({ a, b }) {
    const res = new Array(a.length + b.length).fill(0);
    const frames = [];
    const snap = (hot, banner, note) => frames.push({
      row: row([...a].map((c, i) => cell(c, hot && hot[0] === i ? 'active' : 'idle')), 'num1'),
      row2: row(res.map((v, k) => cell(v, hot && (k === hot[0] + hot[1] + 1) ? 'active' : hot && k === hot[0] + hot[1] ? 'inwin' : 'idle')), 'result positions (num2 digit j pairs with num1 digit i at i + j + 1)'),
      side: { title: 'num2', entries: [...b].map((c, j) => ({ k: `[${j}] ${c}`, tone: hot && hot[1] === j ? 'hit' : 'idle' })) },
      banner, note,
    });
    snap(null, { text: `${a} × ${b}`, tone: 'note' }, `The product has at most ${a.length} + ${b.length} digits. Digit i of num1 times digit j of num2 lands at position i + j + 1, carry at i + j.`);
    for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--) {
      const p = (+a[i]) * (+b[j]) + res[i + j + 1];
      res[i + j + 1] = p % 10;
      res[i + j] += Math.floor(p / 10);
      snap([i, j], { text: `${a[i]} × ${b[j]} (+ what was there) = ${p} → write ${p % 10}, carry ${Math.floor(p / 10)}`, tone: 'active' }, 'Grade-school multiplication, accumulated in one array.');
    }
    const s = res.join('').replace(/^0+/, '') || '0';
    snap(null, { text: `product: ${s}`, tone: 'hit' }, 'Strip leading zeros — and if nothing is left, the answer is "0". O(len1 · len2).');
    return frames;
  }

  function squaresViz({ points, query }) {
    const all = [...points, query];
    const maxX = Math.max(...all.map(p => p[0])) + 1, maxY = Math.max(...all.map(p => p[1])) + 1;
    const cnt = new Map();
    points.forEach(([x, y]) => cnt.set(`${x},${y}`, (cnt.get(`${x},${y}`) || 0) + 1));
    const [qx, qy] = query;
    const frames = [];
    let total = 0;
    const snap = (hot, banner, note) => frames.push({
      grid: { caption: `survey grid (y up) · query at (${qx},${qy})`,
              cells: Array.from({ length: maxY }, (_, ry) => {
                const y = maxY - 1 - ry;
                return Array.from({ length: maxX }, (_, x) => {
                  const k = `${x},${y}`, c = cnt.get(k) || 0;
                  const isQ = x === qx && y === qy;
                  const h = hot.find(p => p[0] === x && p[1] === y);
                  return cell(isQ ? 'Q' : c ? (c > 1 ? `×${c}` : '●') : '', h ? h[2] : isQ ? 'note' : c ? 'inwin' : 'idle');
                });
              }) },
      side: { title: 'squares found', entries: [{ k: 'total', v: total, tone: 'hit' }] },
      banner, note,
    });
    snap([], { text: 'try every stored point as the diagonal', tone: 'note' }, 'A diagonal corner fixes the whole square; the other two corners are then known exactly.');
    for (const [key, c] of cnt) {
      const [px, py] = key.split(',').map(Number);
      if (Math.abs(px - qx) !== Math.abs(py - qy) || px === qx) continue;
      const a = cnt.get(`${px},${qy}`) || 0, b = cnt.get(`${qx},${py}`) || 0;
      total += c * a * b;
      snap([[px, py, 'active'], [px, qy, a ? 'hit' : 'miss'], [qx, py, b ? 'hit' : 'miss']],
           a && b ? { text: `diagonal (${px},${py}): ${c} × ${a} × ${b} = ${c * a * b} square${c * a * b === 1 ? '' : 's'}`, tone: 'hit' }
                  : { text: `diagonal (${px},${py}): a corner is missing`, tone: 'miss' },
           'Multiply the copies at the three corners — duplicates are different points.');
    }
    snap([], { text: `count = ${total}`, tone: 'hit' }, 'One pass over the distinct points: O(n) per count, O(1) per add.');
    return frames;
  }

  /* ======================================================= bits (Ch18) */

  function bitsPattern(input) {
    switch (input.mode) {
      case 'xor': return xorViz(input);
      case 'popcount': return popcountViz(input);
      case 'countbits': return countBitsViz(input);
      case 'reverse': return reverseBitsViz(input);
      case 'missing': return missingViz(input);
      case 'sum': return sumViz(input);
      case 'revint': return revIntViz(input);
      default: return [];
    }
  }

  const bin = (v, width) => (v >>> 0).toString(2).padStart(width, '0').slice(-width).split('');
  const bitRow = (v, width, caption, stateOf) => row(bin(v, width).map((b, i) => cell(b, stateOf ? stateOf(i, b) : (b === '1' ? 'inwin' : 'idle'))), caption);

  function xorViz({ nums }) {
    const W = Math.max(4, ...nums.map(v => Math.abs(v).toString(2).length));
    let x = 0;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === i ? 'active' : k < i ? 'done' : 'idle')), 'packets'),
      row2: bitRow(x, W, `running XOR = ${x}`),
      banner, note,
    });
    snap(-1, { text: 'x = 0', tone: 'note' }, 'a ^ a = 0 and a ^ 0 = a, in any order — so every pair cancels out.');
    nums.forEach((v, i) => {
      x ^= v;
      snap(i, { text: `x ^= ${v} → ${x}`, tone: 'active' }, 'A value seen twice flips the same bits on and then off again.');
    });
    snap(nums.length, { text: `the unpaired packet is ${x}`, tone: 'hit' }, 'One pass, one integer of memory: O(n) time, O(1) space.');
    return frames;
  }

  function popcountViz({ n }) {
    const W = Math.max(8, n.toString(2).length);
    let v = n, c = 0;
    const frames = [];
    const snap = (banner, note) => frames.push({
      row: bitRow(v, W, `n = ${v}`, (i, b) => (b === '1' && i === W - 1 - Math.log2(v & -v) ? 'active' : b === '1' ? 'inwin' : 'idle')),
      side: { title: 'set bits counted', entries: [{ k: 'count', v: c, tone: 'hit' }] },
      banner, note,
    });
    snap({ text: `count the 1 bits of ${n}`, tone: 'note' }, 'n & (n - 1) clears exactly the lowest set bit (highlighted). Count how many times that is possible.');
    while (v) {
      const before = v;
      v &= v - 1; c++;
      snap({ text: `${before} & ${before - 1} = ${v}`, tone: 'active' }, 'Subtracting 1 flips the lowest 1 and every 0 below it; AND keeps only the bits above.');
    }
    snap({ text: `${n} has ${c} set bit${c === 1 ? '' : 's'}`, tone: 'hit' }, 'One loop iteration per set bit.');
    return frames;
  }

  function countBitsViz({ n }) {
    const dp = [0];
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(Array.from({ length: n + 1 }, (_, k) => cell(k < dp.length ? dp[k] : '', k === i ? 'active' : i > 0 && k === (i >> 1) ? 'inwin' : k < dp.length ? 'done' : 'idle')), 'bits[i]'),
      row2: i >= 0 ? bitRow(i, 4, `i = ${i}  (i >> 1 = ${i >> 1}, i & 1 = ${i & 1})`) : null,
      banner, note,
    });
    snap(0, { text: 'bits[0] = 0', tone: 'note' }, 'Every number is a smaller number (itself shifted right) plus at most one bit.');
    for (let i = 1; i <= n; i++) {
      dp.push(dp[i >> 1] + (i & 1));
      snap(i, { text: `bits[${i}] = bits[${i >> 1}] + ${i & 1} = ${dp[i]}`, tone: 'active' }, 'Shifting right drops the lowest bit; add it back only if i is odd.');
    }
    snap(n, { text: `[${dp.join(', ')}]`, tone: 'hit' }, 'Each entry reuses one earlier entry: O(n).');
    return frames;
  }

  function reverseBitsViz({ n }) {
    let src = n >>> 0, out = 0;
    const frames = [];
    const snap = (k, banner, note) => frames.push({
      row: bitRow(src, 32, 'n (shifting right)', (i, b) => (i === 31 && k >= 0 ? 'active' : b === '1' ? 'inwin' : 'idle')),
      row2: bitRow(out, 32, 'result (shifting left)', (i, b) => (i === 31 && k >= 0 ? 'hit' : b === '1' ? 'inwin' : 'idle')),
      banner, note,
    });
    snap(-1, { text: 'all 32 positions, leading zeros included', tone: 'note' }, 'Take n\'s lowest bit, push it onto the result from the right, shift n right — 32 times.');
    for (let k = 0; k < 32; k++) {
      const bit = src & 1;
      out = ((out << 1) | bit) >>> 0;
      src >>>= 1;
      if (k < 6 || k > 28 || bit) snap(k, { text: `round ${k + 1}: moved a ${bit}`, tone: bit ? 'active' : 'idle' }, 'Bit k of n becomes bit 31 - k of the result.');
    }
    snap(32, { text: `reversed: ${out}`, tone: 'hit' }, 'Always exactly 32 rounds: O(1).');
    return frames;
  }

  function missingViz({ nums }) {
    const n = nums.length;
    let x = n;
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === i ? 'active' : k < i ? 'done' : 'idle')), 'frames sent (value)'),
      row2: bitRow(x, 4, `running XOR = ${x}`),
      banner, note,
    });
    snap(-1, { text: `x = n = ${n}`, tone: 'note' }, 'XOR together every index 0..n and every value: each present number cancels against its index.');
    nums.forEach((v, i) => {
      x ^= i ^ v;
      snap(i, { text: `x ^= index ${i} ^ value ${v} → ${x}`, tone: 'active' }, 'Indices and values pair up regardless of order.');
    });
    snap(n, { text: `missing frame: ${x}`, tone: 'hit' }, 'Only the number with no partner survives. O(n) time, O(1) space.');
    return frames;
  }

  function sumViz({ a, b }) {
    const W = 8;
    let x = a, y = b;
    const frames = [];
    const snap = (banner, note) => frames.push({
      row: bitRow(x, W, `a = ${x}`),
      row2: bitRow(y, W, `carry = ${y}`, (i, bit) => (bit === '1' ? 'active' : 'idle')),
      banner, note,
    });
    snap({ text: `${a} + ${b} with gates only`, tone: 'note' }, 'a ^ b adds without carrying; (a & b) << 1 is exactly the carry. Repeat until the carry is gone.');
    while (y !== 0) {
      const carry = (x & y) << 1;
      x ^= y; y = carry;
      snap({ text: `sum without carry ${x}, carry ${y}`, tone: y ? 'active' : 'hit' }, 'Each round the carry moves at least one place left, so it dies out within 32 rounds.');
    }
    snap({ text: `${a} + ${b} = ${x}`, tone: 'hit' }, 'Two\'s complement makes negatives work unchanged in Java. In Python, mask to 32 bits.');
    return frames;
  }

  function revIntViz({ x }) {
    const MAX = 2147483647, MIN = -2147483648;
    let v = x, res = 0;
    const frames = [];
    const snap = (banner, note, tone) => frames.push({
      row: row(String(Math.abs(v)).split('').map(d => cell(d, 'idle')), 'digits left in x'),
      row2: row(String(Math.abs(res)).split('').map(d => cell(d, tone || 'inwin')), `result (sign ${x < 0 ? '−' : '+'})`),
      side: { title: 'guard', entries: [{ k: 'MAX / 10', v: Math.trunc(MAX / 10), tone: 'note' }] },
      banner, note,
    });
    snap({ text: `reverse ${x}`, tone: 'note' }, 'Pop the last digit, push it onto the result — but check for overflow BEFORE pushing.');
    while (v !== 0) {
      const d = v % 10;
      v = Math.trunc(v / 10);
      if (res > Math.trunc(MAX / 10) || (res === Math.trunc(MAX / 10) && d > 7) || res < Math.trunc(MIN / 10) || (res === Math.trunc(MIN / 10) && d < -8)) {
        snap({ text: `${res} × 10 + ${d} would overflow → 0`, tone: 'miss' }, 'The result already exceeds MAX / 10 (or equals it with a digit above 7), so the next push cannot fit in 32 bits.', 'miss');
        return frames;
      }
      res = res * 10 + d;
      snap({ text: `pop ${Math.abs(d)} → result ${res}`, tone: 'active' }, 'Safe: the result is still within MAX / 10.');
    }
    snap({ text: `reversed: ${res}`, tone: 'hit' }, 'O(number of digits).');
    return frames;
  }

  /* ============================================ chapters 1-3: the rest
     Modes added to the Ch1-3 visualizers for problems that had none. */

  const withModes = (base, modes) => input =>
    (input && input.mode && modes[input.mode] ? modes[input.mode](input) : base(input));

  /* ---- Chapter 1 ---- */
  function hashingPattern(input) {
    return { anagram: anagramViz, codec: codecViz, sudoku: sudokuViz }[input.mode](input);
  }

  function anagramViz({ strs }) {
    const groups = new Map();
    const frames = [];
    const snap = (i, banner, note) => frames.push({
      row: row(strs.map((w, k) => cell(w, k === i ? 'active' : k < i ? 'done' : 'idle')), 'words'),
      side: { title: 'key → group', entries: [...groups].map(([k, ws]) => ({ k, v: ws.join(' '), tone: i >= 0 && i < strs.length && k === [...strs[i]].sort().join('') ? 'hit' : 'idle' })) },
      banner, note,
    });
    snap(-1, { text: 'one canonical key per word', tone: 'note' }, 'Anagrams contain the same letters, so sorting the letters gives every member of a group the same key.');
    strs.forEach((w, i) => {
      const key = [...w].sort().join('');
      const fresh = !groups.has(key);
      if (fresh) groups.set(key, []);
      groups.get(key).push(w);
      snap(i, { text: `"${w}" → key "${key}"${fresh ? ' (new group)' : ''}`, tone: fresh ? 'inwin' : 'hit' },
           fresh ? 'No word with these letters yet: start a group.' : `Same letters as ${groups.get(key).slice(0, -1).map(x => `"${x}"`).join(', ')} — same group.`);
    });
    snap(strs.length, { text: `${groups.size} groups`, tone: 'hit' }, 'One hash lookup per word: O(n · k log k). A 26-count tuple key makes it O(n · k).');
    return frames;
  }

  function codecViz({ strs }) {
    const parts = [];
    const frames = [];
    const enc = strs.map(w => `${w.length}#${w}`).join('');
    strs.forEach((w, i) => {
      parts.push(`${w.length}#${w}`);
      frames.push({
        row: row(strs.map((x, k) => cell(x === '' ? '""' : x, k === i ? 'active' : k < i ? 'done' : 'idle')), 'strings'),
        row2: row(parts.map((p, k) => cell(p, k === i ? 'active' : 'inwin')), 'encoded so far'),
        banner: { text: `encode "${w}" as ${w.length}#${w}`, tone: 'active' },
        note: 'Length first, then a #, then the raw characters. The # only marks the end of the length — the string itself may contain anything, even # or digits.',
      });
    });
    let i = 0;
    const out = [];
    while (i < enc.length) {
      let j = i;
      while (enc[j] !== '#') j++;
      const len = +enc.slice(i, j);
      const word = enc.slice(j + 1, j + 1 + len);
      out.push(word);
      frames.push({
        row: row([...enc].map((ch, k) => cell(ch, k >= i && k < j ? 'note' : k > j && k <= j + len ? 'hit' : k < i ? 'done' : 'idle')), 'decoding the wire string'),
        window: { lo: j + 1, hi: j + len },
        row2: row(out.map(w => cell(w === '' ? '""' : w, 'hit')), 'decoded'),
        banner: { text: `read length ${len}, then take exactly ${len} characters`, tone: 'hit' },
        note: 'The decoder never looks for separators inside the string — it counts characters.',
      });
      i = j + 1 + len;
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: `round trip: ${out.length} strings back`, tone: 'hit' }, note: 'O(total length) both ways.' });
    return frames;
  }

  function sudokuViz({ board }) {
    const rows = Array.from({ length: 9 }, () => new Set()), cols = Array.from({ length: 9 }, () => new Set()),
          boxes = Array.from({ length: 9 }, () => new Set());
    const frames = [];
    let bad = null;
    const snap = (r, c, banner, note) => frames.push({
      grid: { caption: 'board · box = (r / 3) * 3 + c / 3',
              cells: board.map((rw, i) => rw.map((v, j) => cell(v === '.' ? '' : v,
                bad && ((i === bad[0] && j === bad[1]) || (i === bad[2] && j === bad[3])) ? 'miss'
                : i === r && j === c ? 'active' : r >= 0 && (i === r || j === c || (Math.floor(i / 3) === Math.floor(r / 3) && Math.floor(j / 3) === Math.floor(c / 3))) ? 'inwin'
                : 'idle'))) },
      banner, note,
    });
    snap(-1, -1, { text: '27 sets: 9 rows, 9 columns, 9 boxes', tone: 'note' }, 'One pass over the filled cells. A digit may appear once per row, once per column and once per 3 × 3 box.');
    for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) {
      const v = board[r][c];
      if (v === '.') continue;
      const b = Math.floor(r / 3) * 3 + Math.floor(c / 3);
      const where = rows[r].has(v) ? 'row' : cols[c].has(v) ? 'column' : boxes[b].has(v) ? 'box' : null;
      if (where) {
        for (let i = 0; i < 9 && !bad; i++) for (let j = 0; j < 9 && !bad; j++) {
          if ((i !== r || j !== c) && board[i][j] === v && (i < r || (i === r && j < c))
              && ((where === 'row' && i === r) || (where === 'column' && j === c)
                  || (where === 'box' && Math.floor(i / 3) * 3 + Math.floor(j / 3) === b))) bad = [r, c, i, j];
        }
        snap(r, c, { text: `${v} already in this ${where} → invalid`, tone: 'miss' }, 'One duplicate is enough: return false immediately.');
        return frames;
      }
      rows[r].add(v); cols[c].add(v); boxes[b].add(v);
      if (frames.length < 40) snap(r, c, { text: `(${r},${c}) = ${v}: new to row ${r}, column ${c}, box ${b}`, tone: 'active' }, 'Record it in all three sets.');
    }
    snap(-1, -1, { text: 'no duplicates → valid', tone: 'hit' }, '81 cells, O(1) set checks each — constant work for a fixed 9 × 9 board.');
    return frames;
  }

  /* ---- Chapter 2 ---- */
  function threeSumViz({ nums }) {
    const a = nums.slice().sort((x, y) => x - y);
    const found = [];
    const frames = [];
    const snap = (i, lo, hi, banner, note) => frames.push({
      row: row(a.map((v, k) => cell(v, k === i ? 'note' : k === lo || k === hi ? 'active' : k < i ? 'done' : 'idle')), 'sorted nums'),
      pointers: [...(i >= 0 ? [{ i, label: 'i', tone: 'violet' }] : []), ...(lo >= 0 ? [{ i: lo, label: 'L' }] : []), ...(hi >= 0 ? [{ i: hi, label: 'R', tone: 'cyan' }] : [])],
      side: { title: `triplets · ${found.length}`, entries: found.map(t => ({ k: `[${t.join(',')}]`, tone: 'hit' })) },
      banner, note,
    });
    snap(-1, -1, -1, { text: 'sort first', tone: 'note' }, 'Fix one number, then find a pair summing to its negation with two pointers. Sorting makes both the pointers and the duplicate skipping work.');
    for (let i = 0; i < a.length - 2 && frames.length < 60; i++) {
      if (i > 0 && a[i] === a[i - 1]) { snap(i, -1, -1, { text: `skip duplicate ${a[i]}`, tone: 'idle' }, 'Same first number as before — it would produce the same triplets.'); continue; }
      let lo = i + 1, hi = a.length - 1;
      while (lo < hi && frames.length < 60) {
        const s = a[i] + a[lo] + a[hi];
        if (s === 0) {
          found.push([a[i], a[lo], a[hi]]);
          snap(i, lo, hi, { text: `${a[i]} + ${a[lo]} + ${a[hi]} = 0 → record`, tone: 'hit' }, 'Move both pointers, skipping equal values so the same triplet is not recorded twice.');
          lo++; hi--;
          while (lo < hi && a[lo] === a[lo - 1]) lo++;
        } else if (s < 0) {
          snap(i, lo, hi, { text: `sum ${s} < 0 → move L right`, tone: 'active' }, 'Too small: only a bigger left value can help.');
          lo++;
        } else {
          snap(i, lo, hi, { text: `sum ${s} > 0 → move R left`, tone: 'active' }, 'Too big: only a smaller right value can help.');
          hi--;
        }
      }
    }
    snap(-1, -1, -1, { text: `${found.length} unique triplets`, tone: 'hit' }, 'O(n log n) sort + O(n²) for the pointer sweeps.');
    return frames;
  }

  function containerViz({ height }) {
    let lo = 0, hi = height.length - 1, best = 0, bl = 0, bh = 0;
    const frames = [];
    const snap = (banner, note) => frames.push({
      row: row(height.map((v, k) => cell(v, k === lo || k === hi ? 'active' : k === bl || k === bh ? 'hit' : k > lo && k < hi ? 'idle' : 'done')), 'wall heights'),
      window: { lo, hi },
      pointers: [{ i: lo, label: 'L' }, { i: hi, label: 'R', tone: 'cyan' }],
      side: { title: 'best area', entries: [{ k: 'best', v: best, tone: 'hit' }, { k: 'walls', v: `${bl}, ${bh}`, tone: 'idle' }] },
      banner, note,
    });
    while (lo < hi) {
      const area = Math.min(height[lo], height[hi]) * (hi - lo);
      if (area > best) { best = area; bl = lo; bh = hi; }
      snap({ text: `min(${height[lo]}, ${height[hi]}) × ${hi - lo} = ${area}`, tone: area === best ? 'hit' : 'active' },
           'The shorter wall limits the water. Moving the taller wall inward can only shrink the width without raising the limit — so move the shorter one.');
      if (height[lo] < height[hi]) lo++; else hi--;
    }
    snap({ text: `largest container: ${best}`, tone: 'hit' }, 'Each step discards one wall forever: O(n).');
    return frames;
  }

  function rainViz({ height }) {
    let lo = 0, hi = height.length - 1, lmax = 0, rmax = 0, total = 0;
    const water = height.map(() => 0);
    const frames = [];
    const snap = (k, banner, note) => frames.push({
      row: row(height.map((v, i) => cell(v, i === k ? 'active' : i < lo || i > hi ? 'done' : 'idle')), 'elevation'),
      row2: row(water.map((w, i) => cell(w || '', w ? 'inwin' : 'idle')), 'water trapped above each bar'),
      pointers: [{ i: lo, label: 'L' }, { i: hi, label: 'R', tone: 'cyan' }],
      side: { title: 'running', entries: [{ k: 'left max', v: lmax }, { k: 'right max', v: rmax }, { k: 'total', v: total, tone: 'hit' }] },
      banner, note,
    });
    snap(-1, { text: 'two pointers, two running maxima', tone: 'note' }, 'Water above a bar = min(tallest to its left, tallest to its right) − its height.');
    while (lo < hi) {
      if (height[lo] < height[hi]) {
        lmax = Math.max(lmax, height[lo]); water[lo] = lmax - height[lo]; total += water[lo];
        snap(lo, { text: `left side: water ${water[lo]} at ${lo}`, tone: 'active' }, 'The right wall is taller, so the left maximum alone decides the water here.');
        lo++;
      } else {
        rmax = Math.max(rmax, height[hi]); water[hi] = rmax - height[hi]; total += water[hi];
        snap(hi, { text: `right side: water ${water[hi]} at ${hi}`, tone: 'active' }, 'The left wall is at least as tall, so the right maximum alone decides the water here.');
        hi--;
      }
    }
    snap(-1, { text: `${total} units trapped`, tone: 'hit' }, 'One pass, O(1) extra space.');
    return frames;
  }

  /* ---- Chapter 3 ---- */
  function stockViz({ prices }) {
    let buy = 0, best = 0, bb = 0, bs = 0;
    const frames = [];
    prices.forEach((p, d) => {
      if (p < prices[buy]) buy = d;
      const profit = p - prices[buy];
      if (profit > best) { best = profit; bb = buy; bs = d; }
      frames.push({
        row: row(prices.map((v, k) => cell(v, k === d ? 'active' : k === buy ? 'inwin' : k === bb || k === bs ? 'hit' : 'idle')), 'price per day'),
        window: { lo: buy, hi: d },
        pointers: [{ i: buy, label: 'buy', tone: 'cyan' }, { i: d, label: 'sell' }],
        side: { title: 'best', entries: [{ k: 'profit', v: best, tone: 'hit' }] },
        banner: { text: buy === d ? `new cheapest day: ${p}` : `sell at ${p}: profit ${profit}`, tone: buy === d ? 'inwin' : 'active' },
        note: 'Keep the cheapest price seen so far; every later day is a candidate sell. A new minimum restarts the window.',
      });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: `max profit ${best}`, tone: 'hit' }, note: 'O(n), O(1) space.' });
    return frames;
  }

  function replaceViz({ s, k }) {
    const count = {};
    let lo = 0, maxf = 0, best = 0;
    const frames = [];
    for (let hi = 0; hi < s.length; hi++) {
      count[s[hi]] = (count[s[hi]] || 0) + 1;
      maxf = Math.max(maxf, count[s[hi]]);
      let shrank = false;
      while (hi - lo + 1 - maxf > k) { count[s[lo]]--; lo++; shrank = true; }
      best = Math.max(best, hi - lo + 1);
      frames.push({
        row: row([...s].map((ch, i) => cell(ch, i === hi ? 'active' : i >= lo && i < hi ? 'inwin' : 'idle')), 's'),
        window: { lo, hi },
        side: { title: 'window', entries: [{ k: 'most frequent', v: maxf }, { k: 'to replace', v: hi - lo + 1 - maxf }, { k: 'best', v: best, tone: 'hit' }] },
        banner: { text: shrank ? `too many replacements → shrink to ${hi - lo + 1}` : `window ${hi - lo + 1}: replace ${hi - lo + 1 - maxf} of ${k}`, tone: shrank ? 'miss' : 'active' },
        note: 'Characters to replace = window length − count of its most frequent letter. Shrink from the left whenever that exceeds k.',
      });
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: `longest: ${best}`, tone: 'hit' }, note: 'Each index enters and leaves the window once: O(n).' });
    return frames;
  }

  function permViz({ s1, s2 }) {
    const need = {}, have = {};
    for (const c of s1) need[c] = (need[c] || 0) + 1;
    const frames = [];
    const m = s1.length;
    const same = () => Object.keys({ ...need, ...have }).every(c => (need[c] || 0) === (have[c] || 0));
    for (let hi = 0; hi < s2.length; hi++) {
      have[s2[hi]] = (have[s2[hi]] || 0) + 1;
      if (hi >= m) have[s2[hi - m]]--;
      const lo = Math.max(0, hi - m + 1);
      const match = hi >= m - 1 && same();
      frames.push({
        row: row([...s2].map((ch, i) => cell(ch, i >= lo && i <= hi ? (match ? 'hit' : 'inwin') : 'idle')), 's2'),
        window: { lo, hi },
        side: { title: `counts (need from "${s1}")`, entries: Object.keys(need).map(c => ({ k: c, v: `${have[c] || 0}/${need[c]}`, tone: (have[c] || 0) === need[c] ? 'hit' : 'idle' })) },
        banner: { text: match ? `"${s2.slice(lo, hi + 1)}" is a permutation → true` : `window "${s2.slice(lo, hi + 1)}"`, tone: match ? 'hit' : 'active' },
        note: 'A fixed-size window slides one step: add the new letter, drop the one that fell out, compare the two count tables.',
      });
      if (match) return frames;
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: 'no window matched → false', tone: 'miss' }, note: 'O(n · 26), or O(n) by tracking how many letters currently match.' });
    return frames;
  }

  function minWindowViz({ s, t }) {
    const need = {};
    for (const c of t) need[c] = (need[c] || 0) + 1;
    const have = {};
    let formed = 0, lo = 0, best = [Infinity, 0, 0];
    const req = Object.keys(need).length;
    const frames = [];
    const snap = (hi, banner, note, tone) => frames.push({
      row: row([...s].map((ch, i) => cell(ch, i >= lo && i <= hi ? (tone || 'inwin') : best[0] < Infinity && i >= best[1] && i <= best[2] ? 'hit' : 'idle')), 's'),
      window: hi >= lo ? { lo, hi } : null,
      side: { title: 'need / have', entries: Object.keys(need).map(c => ({ k: c, v: `${have[c] || 0}/${need[c]}`, tone: (have[c] || 0) >= need[c] ? 'hit' : 'idle' })) },
      banner, note,
    });
    for (let hi = 0; hi < s.length && frames.length < 50; hi++) {
      const c = s[hi];
      have[c] = (have[c] || 0) + 1;
      if (need[c] && have[c] === need[c]) formed++;
      if (formed < req) { snap(hi, { text: `expand to "${s.slice(lo, hi + 1)}"`, tone: 'active' }, 'Not every needed letter is covered yet: keep extending the right edge.'); continue; }
      while (formed === req) {
        if (hi - lo + 1 < best[0]) best = [hi - lo + 1, lo, hi];
        snap(hi, { text: `covers "${t}": "${s.slice(lo, hi + 1)}" (best ${best[0]})`, tone: 'hit' }, 'Valid window — now shrink from the left to find the shortest one ending here.', 'hit');
        const d = s[lo];
        have[d]--;
        if (need[d] && have[d] < need[d]) formed--;
        lo++;
      }
    }
    snap(-1, { text: best[0] < Infinity ? `minimum window: "${s.slice(best[1], best[2] + 1)}"` : 'no window → ""', tone: 'hit' }, 'Each pointer moves forward only: O(|s| + |t|).');
    return frames;
  }

  function maxWindowViz({ nums, k }) {
    const dq = [], out = [];
    const frames = [];
    nums.forEach((x, i) => {
      while (dq.length && dq[0] <= i - k) dq.shift();
      while (dq.length && nums[dq[dq.length - 1]] < x) dq.pop();
      dq.push(i);
      if (i >= k - 1) out.push(nums[dq[0]]);
      frames.push({
        row: row(nums.map((v, j) => cell(v, j === dq[0] ? 'hit' : dq.includes(j) ? 'inwin' : j === i ? 'active' : 'idle')), 'nums'),
        window: { lo: Math.max(0, i - k + 1), hi: i },
        row2: row(dq.map(j => cell(nums[j], j === dq[0] ? 'hit' : 'inwin')), 'deque (indices, values decreasing)'),
        side: { title: 'maxima', entries: out.map(v => ({ k: v, tone: 'hit' })) },
        banner: { text: i >= k - 1 ? `window max = ${nums[dq[0]]}` : `filling the first window`, tone: 'active' },
        note: 'Smaller values behind a newcomer can never be a maximum again — pop them. The front is always the current maximum; drop it once it leaves the window.',
      });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: `[${out.join(', ')}]`, tone: 'hit' }, note: 'Each index is pushed and popped at most once: O(n).' });
    return frames;
  }

  /* ============================================ chapters 4-5: the rest */

  function minStackViz({ ops, args }) {
    const st = [], mins = [], out = [];
    const frames = [];
    const snap = (k, banner, note) => frames.push({
      row: row(st.length ? st.map((v, i) => cell(v, i === st.length - 1 ? 'active' : 'idle')) : [cell('—', 'idle')], 'stack (bottom → top)'),
      row2: row(mins.length ? mins.map((v, i) => cell(v, i === mins.length - 1 ? 'hit' : 'inwin')) : [cell('—', 'idle')], 'min so far, kept alongside'),
      side: { title: 'calls', entries: ops.slice(1, k + 1).map((op, i) => ({ k: `${op}(${(args[i + 1] || []).join(',')})`, v: out[i] === null ? '' : out[i], tone: i === k - 1 ? 'hit' : 'idle' })) },
      banner, note,
    });
    snap(0, { text: 'two stacks, pushed and popped together', tone: 'note' }, 'Next to every value, store the minimum of everything at or below it. getMin is then just a peek.');
    for (let k = 1; k < ops.length; k++) {
      const op = ops[k], a = args[k] || [];
      if (op === 'push') {
        st.push(a[0]); mins.push(mins.length ? Math.min(a[0], mins[mins.length - 1]) : a[0]); out.push(null);
        snap(k, { text: `push ${a[0]} → min is now ${mins[mins.length - 1]}`, tone: 'active' }, 'The new minimum is min(value, previous minimum).');
      } else if (op === 'pop') {
        st.pop(); mins.pop(); out.push(null);
        snap(k, { text: 'pop both stacks', tone: 'idle' }, 'The minimum below the removed value is already stored underneath it — nothing to recompute.');
      } else if (op === 'top') {
        out.push(st[st.length - 1]);
        snap(k, { text: `top → ${st[st.length - 1]}`, tone: 'hit' }, 'Peek the value stack.');
      } else {
        out.push(mins[mins.length - 1]);
        snap(k, { text: `getMin → ${mins[mins.length - 1]}`, tone: 'hit' }, 'Peek the min stack: O(1).');
      }
    }
    return frames;
  }

  function rpnViz({ tokens }) {
    const st = [];
    const frames = [];
    tokens.forEach((tk, i) => {
      let banner, note;
      if ('+-*/'.includes(tk) && tk.length === 1) {
        const b = st.pop(), a = st.pop();
        const v = tk === '+' ? a + b : tk === '-' ? a - b : tk === '*' ? a * b : Math.trunc(a / b);
        st.push(v);
        banner = { text: `${a} ${tk} ${b} = ${v}`, tone: 'hit' };
        note = tk === '/' ? 'Pop the right operand first, then the left. Division truncates toward zero.' : 'Pop the right operand first, then the left, and push the result.';
      } else {
        st.push(+tk);
        banner = { text: `push ${tk}`, tone: 'active' };
        note = 'Numbers wait on the stack until an operator needs them.';
      }
      frames.push({
        row: row(tokens.map((t2, k) => cell(t2, k === i ? 'active' : k < i ? 'done' : 'idle')), 'tokens'),
        row2: row(st.map((v, k) => cell(v, k === st.length - 1 ? 'hit' : 'inwin')), 'stack'),
        banner, note,
      });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: `result: ${st[0]}`, tone: 'hit' }, note: 'One pass, O(n).' });
    return frames;
  }

  function fleetViz({ target, position, speed }) {
    const cars = position.map((p, i) => ({ p, s: speed[i], t: (target - p) / speed[i] })).sort((a, b) => b.p - a.p);
    const fleets = [];
    const frames = [];
    const fmt = x => (Number.isInteger(x) ? x : x.toFixed(2));
    cars.forEach((c, i) => {
      const joins = fleets.length && c.t <= fleets[fleets.length - 1];
      if (!joins) fleets.push(c.t);
      frames.push({
        row: row(cars.map((x, k) => cell(`${x.p}`, k === i ? 'active' : k < i ? 'done' : 'idle')), 'cars, closest to the target first (position)'),
        row2: row(cars.map((x, k) => cell(fmt(x.t), k === i ? (joins ? 'inwin' : 'hit') : 'idle')), 'hours to reach the target alone'),
        side: { title: `fleets · ${fleets.length}`, entries: fleets.map(t => ({ k: `arrives at ${fmt(t)}`, tone: 'hit' })) },
        banner: joins ? { text: `car at ${c.p} catches the fleet ahead (${fmt(c.t)} ≤ ${fmt(fleets[fleets.length - 1])})`, tone: 'inwin' }
                      : { text: `car at ${c.p} is slower → new fleet arriving at ${fmt(c.t)}`, tone: 'hit' },
        note: 'Process cars from the front. A car that would arrive no later than the fleet ahead catches up and travels with it; otherwise it leads a new fleet.',
      });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: `${fleets.length} fleets`, tone: 'hit' }, note: 'Sort plus one pass: O(n log n).' });
    return frames;
  }

  function histogramViz({ heights }) {
    const st = [];
    let best = 0, bl = -1, bh = -1;
    const frames = [];
    const h = heights.concat([0]);
    const snap = (i, banner, note, win) => frames.push({
      row: row(heights.map((v, k) => cell(v, win && k >= win[0] && k <= win[1] ? 'hit' : k === i ? 'active' : st.some(e => e[0] === k) ? 'inwin' : 'idle')), 'bar heights'),
      window: win ? { lo: win[0], hi: win[1] } : null,
      row2: row(st.length ? st.map(([k, v]) => cell(`${v}@${k}`, 'inwin')) : [cell('—', 'idle')], 'stack (start index, height) — heights increasing'),
      side: { title: 'best', entries: [{ k: 'area', v: best, tone: 'hit' }] },
      banner, note,
    });
    for (let i = 0; i < h.length; i++) {
      let start = i;
      while (st.length && st[st.length - 1][1] > h[i]) {
        const [k, v] = st.pop();
        const area = v * (i - k);
        if (area > best) { best = area; bl = k; bh = i - 1; }
        snap(i, { text: `pop height ${v}: spans ${k}..${i - 1} → area ${area}`, tone: 'active' }, `A shorter bar at ${i} ends every taller rectangle still open. The popped bar could extend back to ${k}.`, [k, i - 1]);
        start = k;
      }
      if (i < heights.length) {
        st.push([start, h[i]]);
        snap(i, { text: `push ${h[i]} starting at ${start}`, tone: 'inwin' }, 'It can extend left to where the last popped bar began.');
      }
    }
    snap(-1, { text: `largest rectangle: ${best}`, tone: 'hit' }, 'Each bar is pushed and popped once: O(n).', bl >= 0 ? [bl, bh] : null);
    return frames;
  }

  function matrixSearchViz({ matrix, target }) {
    const R = matrix.length, C = matrix[0].length;
    let lo = 0, hi = R * C - 1;
    const frames = [];
    const snap = (mid, banner, note) => frames.push({
      grid: { caption: `matrix read as one sorted list of ${R * C}`, cells: matrix.map((rw, r) => rw.map((v, c) => {
        const k = r * C + c;
        return cell(v, k === mid ? (v === target ? 'hit' : 'active') : k >= lo && k <= hi ? 'inwin' : 'done');
      })) },
      side: { title: 'search range', entries: [{ k: 'lo', v: lo }, { k: 'hi', v: hi }] },
      banner, note,
    });
    snap(-1, { text: `find ${target}`, tone: 'note' }, 'Rows are sorted and each row starts after the previous one ends, so index k maps to (k / cols, k % cols).');
    while (lo <= hi) {
      const mid = (lo + hi) >> 1, v = matrix[Math.floor(mid / C)][mid % C];
      if (v === target) { snap(mid, { text: `matrix[${Math.floor(mid / C)}][${mid % C}] = ${v} → found`, tone: 'hit' }, 'O(log(m · n)).'); return frames; }
      snap(mid, { text: `mid ${mid} → (${Math.floor(mid / C)},${mid % C}) = ${v} ${v < target ? '<' : '>'} ${target}`, tone: 'active' }, v < target ? 'Discard the left half.' : 'Discard the right half.');
      if (v < target) lo = mid + 1; else hi = mid - 1;
    }
    snap(-1, { text: `${target} is not in the matrix`, tone: 'miss' }, 'The range emptied out.');
    return frames;
  }

  function kokoViz({ piles, h }) {
    let lo = 1, hi = Math.max(...piles), ans = hi;
    const frames = [];
    while (lo <= hi) {
      const k = (lo + hi) >> 1;
      const hours = piles.map(p => Math.ceil(p / k));
      const total = hours.reduce((a, b) => a + b, 0);
      const ok = total <= h;
      if (ok) ans = k;
      frames.push({
        row: row(piles.map(p => cell(p, 'idle')), 'piles'),
        row2: row(hours.map(x => cell(x, ok ? 'hit' : 'miss')), `hours per pile at speed ${k}`),
        side: { title: 'speed range', entries: [{ k: 'lo', v: lo }, { k: 'hi', v: hi }, { k: 'best ok', v: ans, tone: 'hit' }] },
        banner: { text: `speed ${k}: ${total} hours ${ok ? '≤' : '>'} ${h}`, tone: ok ? 'hit' : 'miss' },
        note: ok ? 'Fast enough — try slower speeds to find the minimum.' : 'Too slow — every slower speed fails too, so go faster.',
      });
      if (ok) hi = k - 1; else lo = k + 1;
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: `minimum speed: ${ans}`, tone: 'hit' }, note: 'Binary search over the ANSWER: O(n · log(max pile)).' });
    return frames;
  }

  function rotatedSearchViz({ nums, target }) {
    let lo = 0, hi = nums.length - 1;
    const frames = [];
    const snap = (mid, sortedSide, banner, note) => frames.push({
      row: row(nums.map((v, k) => cell(v, k === mid ? (v === target ? 'hit' : 'active') : k < lo || k > hi ? 'done'
        : sortedSide && k >= sortedSide[0] && k <= sortedSide[1] ? 'inwin' : 'idle')), 'rotated sorted array'),
      pointers: [{ i: lo, label: 'lo' }, { i: hi, label: 'hi', tone: 'cyan' }, ...(mid >= 0 ? [{ i: mid, label: 'mid', tone: 'violet' }] : [])],
      banner, note,
    });
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (nums[mid] === target) { snap(mid, null, { text: `nums[${mid}] = ${target} → found`, tone: 'hit' }, 'O(log n).'); return frames; }
      if (nums[lo] <= nums[mid]) {
        const inLeft = nums[lo] <= target && target < nums[mid];
        snap(mid, [lo, mid], { text: `left half [${lo}..${mid}] is sorted; ${target} ${inLeft ? 'is' : 'is not'} in it`, tone: 'active' }, 'At least one half of a rotated array is always sorted — and a sorted half can be checked with two comparisons.');
        if (inLeft) hi = mid - 1; else lo = mid + 1;
      } else {
        const inRight = nums[mid] < target && target <= nums[hi];
        snap(mid, [mid, hi], { text: `right half [${mid}..${hi}] is sorted; ${target} ${inRight ? 'is' : 'is not'} in it`, tone: 'active' }, 'At least one half of a rotated array is always sorted — and a sorted half can be checked with two comparisons.');
        if (inRight) lo = mid + 1; else hi = mid - 1;
      }
    }
    snap(-1, null, { text: `${target} not found → -1`, tone: 'miss' }, 'The range emptied out.');
    return frames;
  }

  function timeMapViz({ ops, args }) {
    const store = {};
    const frames = [];
    const out = [];
    for (let k = 1; k < ops.length; k++) {
      const a = args[k];
      if (ops[k] === 'set') {
        (store[a[0]] = store[a[0]] || []).push([a[2], a[1]]);
        out.push(null);
        frames.push({
          row: row(store[a[0]].map(([t, v], i) => cell(`${t}:${v}`, i === store[a[0]].length - 1 ? 'active' : 'inwin')), `history of "${a[0]}" (timestamps increasing)`),
          side: { title: 'calls', entries: out.map((o, i) => ({ k: `${ops[i + 1]}(${args[i + 1].join(',')})`, v: o ?? '', tone: 'idle' })) },
          banner: { text: `set ${a[0]} = ${a[1]} at ${a[2]}`, tone: 'active' },
          note: 'Timestamps only ever increase, so appending keeps each history sorted — no sorting needed.',
        });
      } else {
        const hist = store[a[0]] || [];
        let lo = 0, hi = hist.length - 1, res = '';
        while (lo <= hi) { const m = (lo + hi) >> 1; if (hist[m][0] <= a[1]) { res = hist[m][1]; lo = m + 1; } else hi = m - 1; }
        out.push(res);
        frames.push({
          row: row(hist.map(([t, v]) => cell(`${t}:${v}`, t <= a[1] ? (v === res && t === Math.max(...hist.filter(x => x[0] <= a[1]).map(x => x[0])) ? 'hit' : 'inwin') : 'done')), `history of "${a[0]}"`),
          side: { title: 'calls', entries: out.map((o, i) => ({ k: `${ops[i + 1]}(${args[i + 1].join(',')})`, v: o ?? '', tone: i === out.length - 1 ? 'hit' : 'idle' })) },
          banner: { text: `get(${a[0]}, ${a[1]}) → ${res === '' ? '""' : `"${res}"`}`, tone: res === '' ? 'miss' : 'hit' },
          note: 'Binary search for the LAST timestamp ≤ the query: O(log n) per get.',
        });
      }
    }
    return frames;
  }

  function medianViz({ nums1, nums2 }) {
    let A = nums1, B = nums2;
    if (A.length > B.length) [A, B] = [B, A];
    const total = A.length + B.length, half = Math.floor((total + 1) / 2);
    let lo = 0, hi = A.length;
    const frames = [];
    while (lo <= hi) {
      const i = (lo + hi) >> 1, j = half - i;
      const Al = i > 0 ? A[i - 1] : -Infinity, Ar = i < A.length ? A[i] : Infinity;
      const Bl = j > 0 ? B[j - 1] : -Infinity, Br = j < B.length ? B[j] : Infinity;
      const ok = Al <= Br && Bl <= Ar;
      const show = x => (x === Infinity ? '+∞' : x === -Infinity ? '−∞' : x);
      frames.push({
        row: row(A.map((v, k) => cell(v, k < i ? 'inwin' : 'note')), `shorter array: take ${i} on the left`),
        row2: row(B.map((v, k) => cell(v, k < j ? 'inwin' : 'note')), `longer array: take ${j} on the left (${half} in total)`),
        side: { title: 'cut', entries: [{ k: 'A left max', v: show(Al) }, { k: 'A right min', v: show(Ar) }, { k: 'B left max', v: show(Bl) }, { k: 'B right min', v: show(Br) }] },
        banner: ok ? { text: 'every left value ≤ every right value → correct cut', tone: 'hit' }
                   : { text: Al > Br ? `${show(Al)} > ${show(Br)}: take fewer from the short array` : `${show(Bl)} > ${show(Ar)}: take more from the short array`, tone: 'miss' },
        note: 'Binary search on how many elements the shorter array contributes to the left half; the longer array supplies the rest.',
      });
      if (ok) {
        const med = total % 2 ? Math.max(Al, Bl) : (Math.max(Al, Bl) + Math.min(Ar, Br)) / 2;
        frames.push({ ...frames[frames.length - 1], banner: { text: `median = ${med}`, tone: 'hit' }, note: 'O(log(min(m, n))).' });
        return frames;
      }
      if (Al > Br) hi = i - 1; else lo = i + 1;
    }
    return frames;
  }

  /* ============================================ chapter 6: the rest */

  const chainRow = (vals, caption, stateOf) => row(vals.length ? vals.map((v, i) => cell(v, stateOf ? stateOf(i) : 'idle')) : [cell('∅', 'idle')], caption);

  function mergeTwoViz({ l1, l2 }) {
    let i = 0, j = 0;
    const out = [];
    const frames = [];
    const snap = (banner, note) => frames.push({
      row: chainRow(l1, 'list1', k => (k < i ? 'done' : k === i ? 'active' : 'idle')),
      row2: chainRow(l2, 'list2', k => (k < j ? 'done' : k === j ? 'active' : 'idle')),
      side: { title: 'merged', entries: out.length ? [{ k: out.join(' → '), tone: 'hit' }] : [] },
      banner, note,
    });
    snap({ text: 'dummy → …', tone: 'note' }, 'A dummy head means the first real node needs no special case. Keep a tail pointer and splice the smaller head onto it.');
    while (i < l1.length && j < l2.length) {
      const fromA = l1[i] <= l2[j];
      out.push(fromA ? l1[i] : l2[j]);
      snap({ text: `${l1[i]} vs ${l2[j]} → take ${fromA ? l1[i] : l2[j]}`, tone: 'active' }, 'Relink the smaller node to the tail; no new nodes are created.');
      if (fromA) i++; else j++;
    }
    const rest = i < l1.length ? l1.slice(i) : l2.slice(j);
    out.push(...rest);
    i = l1.length; j = l2.length;
    snap({ text: rest.length ? `one list ran out → attach the rest (${rest.join(' → ')})` : 'both lists used up', tone: 'hit' }, 'The remainder is already sorted: link it in one step. O(n + m).');
    return frames;
  }

  function reorderViz({ head }) {
    const n = head.length;
    const frames = [];
    let slow = 0, fast = 0;
    frames.push({ row: chainRow(head, 'list', k => (k === 0 ? 'active' : 'idle')), pointers: [{ i: 0, label: 'slow' }, { i: 0, label: 'fast', tone: 'cyan' }],
                  banner: { text: 'step 1: find the middle', tone: 'note' }, note: 'Slow moves one node per step, fast moves two. When fast runs out, slow is at the middle.' });
    while (fast + 2 < n || fast + 1 < n) {
      if (fast + 1 >= n) break;
      slow++; fast = Math.min(n - 1, fast + 2);
      frames.push({ row: chainRow(head, 'list', k => (k === slow ? 'active' : k <= fast ? 'inwin' : 'idle')), pointers: [{ i: slow, label: 'slow' }, { i: fast, label: 'fast', tone: 'cyan' }],
                    banner: { text: `slow at ${head[slow]}, fast at ${head[fast]}`, tone: 'active' }, note: 'Fast covers twice the distance.' });
      if (fast === n - 1) break;
    }
    const mid = Math.floor((n - 1) / 2);
    const first = head.slice(0, mid + 1), second = head.slice(mid + 1).reverse();
    frames.push({ row: chainRow(first, 'first half'), row2: chainRow(second, 'second half, reversed', () => 'inwin'),
                  banner: { text: 'step 2: cut after the middle and reverse the second half', tone: 'inwin' }, note: 'Reversal in place, as in Reverse Linked List.' });
    const out = [];
    for (let k = 0; k < first.length; k++) {
      out.push(first[k]);
      if (k < second.length) out.push(second[k]);
      frames.push({ row: chainRow(first, 'first half', x => (x <= k ? 'done' : 'idle')), row2: chainRow(second, 'second half, reversed', x => (x <= k ? 'done' : 'inwin')),
                    side: { title: 'reordered', entries: [{ k: out.join(' → '), tone: 'hit' }] },
                    banner: { text: `weave: ${first[k]}${k < second.length ? ` then ${second[k]}` : ''}`, tone: 'active' }, note: 'Step 3: alternate one node from each half.' });
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: out.join(' → '), tone: 'hit' }, note: 'Three linear passes, O(1) extra space.' });
    return frames;
  }

  function nthViz({ head, n }) {
    const vals = ['dummy', ...head];
    const frames = [];
    let fast = 0, slow = 0;
    for (let k = 0; k <= n; k++) {
      fast = k;
      frames.push({ row: chainRow(vals, 'dummy + list', i => (i === fast ? 'active' : 'idle')), pointers: [{ i: slow, label: 'slow' }, { i: fast, label: 'fast', tone: 'cyan' }],
                    banner: { text: `fast moves ahead: gap ${fast - slow}`, tone: 'active' }, note: `Open a gap of n + 1 = ${n + 1} nodes between the pointers.` });
    }
    while (fast < vals.length - 1) {
      fast++; slow++;
      frames.push({ row: chainRow(vals, 'dummy + list', i => (i === fast || i === slow ? 'active' : 'idle')), pointers: [{ i: slow, label: 'slow' }, { i: fast, label: 'fast', tone: 'cyan' }],
                    banner: { text: 'move both', tone: 'inwin' }, note: 'The gap stays fixed. When fast reaches the last node, slow sits just before the node to remove.' });
    }
    const removed = vals[slow + 1];
    const out = vals.filter((_, i) => i !== slow + 1).slice(1);
    frames.push({ row: chainRow(vals, 'dummy + list', i => (i === slow + 1 ? 'miss' : i === slow ? 'hit' : 'idle')), pointers: [{ i: slow, label: 'slow' }],
                  banner: { text: `slow.next = slow.next.next → removed ${removed}`, tone: 'hit' }, note: `Result: ${out.join(' → ') || '∅'}. One pass, and the dummy handles removing the head.` });
    return frames;
  }

  function randomCopyViz({ nodes }) {
    const frames = [];
    const copied = [];
    const label = i => (i == null ? 'null' : nodes[i][0]);
    const orig = () => row(nodes.map(([v, r], i) => cell(`${v}→${label(r)}`, 'idle')), 'original (value → random)');
    frames.push({ row: orig(), banner: { text: 'pass 1: one copy per node, in a map', tone: 'note' }, note: 'Random pointers can point forward, so a copy may be needed before it has been created. Make every copy first.' });
    nodes.forEach(([v], i) => {
      copied.push(`${v}'`);
      frames.push({ row: orig(), row2: row(copied.map((c, k) => cell(c, k === i ? 'active' : 'inwin')), 'copies (old → new map)'),
                    banner: { text: `map[${v}] = new node ${v}'`, tone: 'active' }, note: 'Copies have no pointers yet.' });
    });
    nodes.forEach(([v, r], i) => {
      frames.push({ row: orig(), row2: row(copied.map((c, k) => cell(k <= i ? `${c}→${label(nodes[k][1])}'` : c, k === i ? 'hit' : k < i ? 'done' : 'inwin')), 'copies wired'),
                    banner: { text: `${v}'.next = map[${label(i + 1 < nodes.length ? i + 1 : null)}], ${v}'.random = map[${label(r)}]`, tone: 'hit' },
                    note: 'Pass 2: every pointer on the copy goes through the map, never to an original node.' });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: 'deep copy complete', tone: 'hit' }, note: 'O(n) time and O(n) for the map (or O(1) by interleaving copies into the original list).' });
    return frames;
  }

  function addTwoViz({ l1, l2 }) {
    const out = [];
    let carry = 0;
    const frames = [];
    const n = Math.max(l1.length, l2.length);
    for (let k = 0; k < n || carry; k++) {
      const a = l1[k] || 0, b = l2[k] || 0, s = a + b + carry;
      out.push(s % 10);
      frames.push({ row: chainRow(l1, 'l1 (ones digit first)', i => (i === k ? 'active' : i < k ? 'done' : 'idle')),
                    row2: chainRow(l2, 'l2 (ones digit first)', i => (i === k ? 'active' : i < k ? 'done' : 'idle')),
                    side: { title: 'sum list', entries: [{ k: out.join(' → '), tone: 'hit' }, { k: 'carry', v: Math.floor(s / 10) }] },
                    banner: { text: `${a} + ${b} + carry ${carry} = ${s} → digit ${s % 10}, carry ${Math.floor(s / 10)}`, tone: 'active' },
                    note: 'Digits are stored ones-first, so this is grade-school addition from left to right. A missing digit counts as 0; a final carry adds a node.' });
      carry = Math.floor(s / 10);
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: `result: ${out.join(' → ')}`, tone: 'hit' }, note: 'O(max(m, n)).' });
    return frames;
  }

  function duplicateViz({ nums }) {
    const n = nums.length;
    const at = ring(n, 0.5, 0.5, 0.4, 0.42);
    const frames = [];
    const graph = (slow, fast, extra) => ({ caption: 'each index points to the index nums[i]', h: 200,
      nodes: nums.map((v, i) => ({ id: i, label: i, ...at[i], badge: `=${v}`, state: i === slow && i === fast ? 'hit' : i === slow ? 'active' : i === fast ? 'note' : extra && extra.includes(i) ? 'inwin' : 'idle' })),
      edges: nums.map((v, i) => ({ a: i, b: v, dir: true, state: 'idle', off: nums[v] === i && v !== i ? 5 : 0 })) });
    let slow = 0, fast = 0;
    frames.push({ graph: graph(0, 0), banner: { text: 'read the array as a linked list', tone: 'note' }, note: 'Values lie in 1..n, so following i → nums[i] never leaves the array, and two indices pointing at the same value form a cycle. The duplicate is where the cycle begins.' });
    do {
      slow = nums[slow]; fast = nums[nums[fast]];
      frames.push({ graph: graph(slow, fast), banner: { text: `slow → ${slow}, fast → ${fast}`, tone: 'active' }, note: 'Phase 1 (Floyd): slow takes one step, fast takes two, until they meet inside the cycle.' });
    } while (slow !== fast);
    let p = 0;
    frames.push({ graph: graph(slow, p, [slow]), banner: { text: `met at ${slow}; restart one pointer at 0`, tone: 'inwin' }, note: 'Phase 2: one pointer from the start, one from the meeting point, both one step at a time.' });
    while (p !== slow) {
      p = nums[p]; slow = nums[slow];
      frames.push({ graph: graph(slow, p), banner: { text: `pointers at ${p} and ${slow}`, tone: 'active' }, note: 'They meet exactly at the entrance to the cycle.' });
    }
    frames.push({ graph: graph(p, p), banner: { text: `duplicate = ${p}`, tone: 'hit' }, note: 'O(n) time, O(1) space, and the array is never modified.' });
    return frames;
  }

  function lruViz({ capacity, ops, args }) {
    let order = [];   // most recent first
    const map = new Map();
    const frames = [];
    const outs = [];
    for (let k = 1; k < ops.length; k++) {
      const a = args[k];
      let banner, note, hot = null;
      if (ops[k] === 'put') {
        const [key, val] = a;
        if (map.has(key)) order = order.filter(x => x !== key);
        map.set(key, val); order.unshift(key); hot = key;
        let evicted = null;
        if (order.length > capacity) { evicted = order.pop(); map.delete(evicted); }
        banner = { text: `put(${key}, ${val})${evicted != null ? ` → evict ${evicted}` : ''}`, tone: evicted != null ? 'miss' : 'active' };
        note = evicted != null ? `Over capacity: drop the least recently used key (${evicted}) from the tail of the list and from the map.` : 'Insert at the front (most recent) and record it in the map.';
        outs.push('');
      } else {
        const key = a[0];
        if (map.has(key)) { order = order.filter(x => x !== key); order.unshift(key); hot = key; }
        const v = map.has(key) ? map.get(key) : -1;
        banner = { text: `get(${key}) → ${v}`, tone: v === -1 ? 'miss' : 'hit' };
        note = v === -1 ? 'Not in the map.' : 'Found through the map in O(1); move its node to the front because it was just used.';
        outs.push(v);
      }
      frames.push({
        row: row(order.length ? order.map(x => cell(`${x}:${map.get(x)}`, x === hot ? 'active' : 'inwin')) : [cell('∅', 'idle')], 'doubly linked list (most recent first)'),
        side: { title: `calls (capacity ${capacity})`, entries: outs.map((o, i) => ({ k: `${ops[i + 1]}(${args[i + 1].join(',')})`, v: o, tone: i === outs.length - 1 ? 'hit' : 'idle' })) },
        banner, note,
      });
    }
    return frames;
  }

  function mergeKViz({ lists }) {
    const h = makeHeap((x, y) => x[0] < y[0]);
    const idx = lists.map(() => 0);
    const out = [];
    const frames = [];
    lists.forEach((l, i) => { if (l.length) h.push([l[0], i]); });
    const snap = (banner, note) => frames.push({
      tree: heapTree(h.a.map(([v, i]) => `${v}·L${i}`), i => (i === 0 ? 'active' : 'idle'), 'min-heap of list heads (value·list)'),
      row: row(out.length ? out.map(v => cell(v, 'hit')) : [cell('∅', 'idle')], 'merged'),
      side: { title: 'lists', entries: lists.map((l, i) => ({ k: `L${i}`, v: l.slice(idx[i]).join(' → ') || '∅', tone: 'idle' })) },
      banner, note,
    });
    snap({ text: `heap holds the head of each of ${lists.length} lists`, tone: 'note' }, 'The smallest remaining node is always one of the current heads, so keep only the heads in a heap.');
    while (h.a.length && frames.length < 40) {
      const [v, i] = h.pop();
      out.push(v); idx[i]++;
      if (idx[i] < lists[i].length) h.push([lists[i][idx[i]], i]);
      snap({ text: `pop ${v} from L${i}${idx[i] < lists[i].length ? `, push its next node ${lists[i][idx[i]]}` : ''}`, tone: 'active' }, 'Each node passes through the heap once: O(N log k) for N nodes over k lists.');
    }
    snap({ text: `merged ${out.length} nodes`, tone: 'hit' }, 'Pairwise merging (divide and conquer) is the other O(N log k) approach.');
    return frames;
  }

  function kGroupViz({ head, k }) {
    let cur = head.slice();
    const frames = [];
    frames.push({ row: chainRow(cur, 'list'), banner: { text: `reverse every ${k} nodes`, tone: 'note' }, note: 'Check that k nodes remain before touching a group; a short final group stays as it is.' });
    for (let s = 0; s + k <= cur.length; s += k) {
      frames.push({ row: chainRow(cur, 'list', i => (i >= s && i < s + k ? 'active' : i < s ? 'done' : 'idle')), window: { lo: s, hi: s + k - 1 },
                    banner: { text: `group ${s / k + 1}: ${cur.slice(s, s + k).join(' → ')}`, tone: 'active' }, note: 'Count ahead: there are k nodes, so this group gets reversed.' });
      cur = [...cur.slice(0, s), ...cur.slice(s, s + k).reverse(), ...cur.slice(s + k)];
      frames.push({ row: chainRow(cur, 'list', i => (i >= s && i < s + k ? 'hit' : i < s ? 'done' : 'idle')), window: { lo: s, hi: s + k - 1 },
                    banner: { text: `reversed → ${cur.slice(s, s + k).join(' → ')}`, tone: 'hit' }, note: 'Reverse in place, then link the previous group\'s tail to this group\'s new head, and this group\'s new tail to whatever follows.' });
    }
    const leftover = cur.length % k;
    frames.push({ row: chainRow(cur, 'list', i => (i >= cur.length - leftover ? 'idle' : 'done')), banner: { text: leftover ? `${leftover} node${leftover === 1 ? '' : 's'} left — fewer than ${k}, keep as is` : 'all groups reversed', tone: 'hit' },
                  note: 'O(n) time, O(1) extra space.' });
    return frames;
  }

  /* ============================================ chapter 7: the rest
     A mutable tree (nodes with left/right ids) re-laid-out every frame, so
     inversion and construction can change the shape as they go. */

  function treeFrom(level) {
    const nodes = buildTree(level).map(nd => ({ id: nd.id, val: nd.val, left: nd.left, right: nd.right }));
    return { nodes, root: nodes.length ? 0 : null };
  }

  function layoutTree(T) {
    const out = [];
    let rank = 0;
    const visit = (id, depth, parent) => {
      if (id == null) return;
      const nd = T.nodes[id];
      visit(nd.left, depth + 1, id);
      out.push({ id, val: nd.val, depth, order: rank++, parent });
      visit(nd.right, depth + 1, id);
    };
    visit(T.root, 0, null);
    return out;
  }

  function paintTree(T, stateOf, caption, labelOf) {
    return { caption, nodes: layoutTree(T).map(nd => ({ ...nd, val: labelOf ? labelOf(nd.id) : nd.val, state: stateOf(nd.id) })) };
  }

  /* Two trees side by side in a graph frame (Same Tree, Subtree). */
  function twoTrees(A, B, stateA, stateB, caption) {
    const place = (T, x0, w, prefix, stateOf) => {
      const lay = layoutTree(T);
      const maxD = Math.max(1, ...lay.map(n => n.depth));
      const n = Math.max(1, lay.length);
      return {
        nodes: lay.map(nd => ({ id: prefix + nd.id, label: nd.val, x: x0 + ((nd.order + 0.5) / n) * w, y: nd.depth / maxD, state: stateOf(nd.id) })),
        edges: lay.filter(nd => nd.parent != null).map(nd => ({ a: prefix + nd.parent, b: prefix + nd.id, state: 'idle' })),
      };
    };
    const a = place(A, 0, 0.44, 'a', stateA), b = place(B, 0.56, 0.44, 'b', stateB);
    return { caption, h: 190, nodes: [...a.nodes, ...b.nodes], edges: [...a.edges, ...b.edges] };
  }

  function invertViz({ root }) {
    const T = treeFrom(root);
    const frames = [];
    const done = new Set();
    const snap = (cur, banner, note) => frames.push({ tree: paintTree(T, id => (id === cur ? 'active' : done.has(id) ? 'hit' : 'idle'), 'tree (mirrors as it goes)'), banner, note });
    snap(null, { text: 'swap left and right at every node', tone: 'note' }, 'Inverting the whole tree = swapping the two children of every node; the order does not matter.');
    const go = id => {
      if (id == null) return;
      const nd = T.nodes[id];
      [nd.left, nd.right] = [nd.right, nd.left];
      done.add(id);
      snap(id, { text: `swap the children of ${nd.val}`, tone: 'active' }, 'Then invert both subtrees the same way (recursion, or a queue).');
      go(nd.left); go(nd.right);
    };
    go(T.root);
    snap(null, { text: 'mirrored', tone: 'hit' }, 'Every node visited once: O(n).');
    return frames;
  }

  /* Generic post-order run: compute(id, leftResult, rightResult) -> {v, banner, note, tone}. */
  function postOrderViz(T, compute, captionOf, labelFmt, finish) {
    const res = new Map();
    const frames = [];
    const snap = (cur, banner, note, extra) => frames.push({
      tree: paintTree(T, id => (id === cur ? 'active' : extra && extra.has(id) ? 'hit' : res.has(id) ? 'done' : 'idle'), captionOf(),
                      id => (res.has(id) ? labelFmt(T.nodes[id].val, res.get(id)) : T.nodes[id].val)),
      banner, note,
    });
    snap(null, { text: 'post-order: children first', tone: 'note' }, 'Each node can only answer once both of its subtrees have answered.');
    const go = id => {
      if (id == null) return undefined;
      const nd = T.nodes[id];
      const L = go(nd.left), R = go(nd.right);
      const r = compute(id, L, R);
      res.set(id, r.v);
      snap(id, r.banner, r.note);
      return r.v;
    };
    const top = go(T.root);
    finish(snap, top, res);
    return frames;
  }

  function depthViz({ root }) {
    const T = treeFrom(root);
    return postOrderViz(T, (id, L = 0, R = 0) => ({ v: 1 + Math.max(L, R), banner: { text: `depth(${T.nodes[id].val}) = 1 + max(${L}, ${R}) = ${1 + Math.max(L, R)}`, tone: 'active' },
                                                    note: 'A missing child has depth 0.' }),
      () => 'tree · label = value:depth', (v, d) => `${v}:${d}`,
      (snap, top) => snap(null, { text: `maximum depth ${top || 0}`, tone: 'hit' }, 'O(n) time, O(height) recursion.'));
  }

  function diameterViz({ root }) {
    const T = treeFrom(root);
    let best = 0, at = null;
    return postOrderViz(T, (id, L = 0, R = 0) => {
      if (L + R > best) { best = L + R; at = id; }
      return { v: 1 + Math.max(L, R), banner: { text: `${T.nodes[id].val}: path through it = ${L} + ${R} = ${L + R} edges (best ${best})`, tone: L + R === best ? 'hit' : 'active' },
               note: 'The longest path through a node joins its two deepest branches. Return the height upward; keep the best diameter on the side.' };
    }, () => 'tree · label = value:height', (v, h) => `${v}:${h}`,
    (snap) => snap(null, { text: `diameter ${best} (through ${at != null ? T.nodes[at].val : '—'})`, tone: 'hit' }, 'One post-order pass: O(n).', new Set(at != null ? [at] : [])));
  }

  function balancedViz({ root }) {
    const T = treeFrom(root);
    let bad = null;
    return postOrderViz(T, (id, L = 0, R = 0) => {
      if (L === -1 || R === -1) return { v: -1, banner: { text: `${T.nodes[id].val}: a subtree is already unbalanced`, tone: 'miss' }, note: 'Pass the failure upward without more work.' };
      if (Math.abs(L - R) > 1) { bad = id; return { v: -1, banner: { text: `${T.nodes[id].val}: heights ${L} and ${R} differ by more than 1`, tone: 'miss' }, note: 'Unbalanced here — mark it with -1.' }; }
      return { v: 1 + Math.max(L, R), banner: { text: `${T.nodes[id].val}: heights ${L} and ${R} → ok, height ${1 + Math.max(L, R)}`, tone: 'active' }, note: 'Balanced at this node; report its height.' };
    }, () => 'tree · label = value:height (-1 = unbalanced)', (v, h) => `${v}:${h}`,
    (snap, top) => snap(bad, { text: top === -1 ? 'not balanced' : 'balanced', tone: top === -1 ? 'miss' : 'hit' }, 'Heights and the check in one pass: O(n), instead of recomputing heights at every node.'));
  }

  function sameViz({ p, q }) {
    const A = treeFrom(p), B = treeFrom(q);
    const frames = [];
    const seenA = new Set(), seenB = new Set();
    let curA = null, curB = null, verdict = null;
    const snap = (banner, note) => frames.push({ graph: twoTrees(A, B, id => (id === curA ? (verdict === false ? 'miss' : 'active') : seenA.has(id) ? 'hit' : 'idle'),
                                                                     id => (id === curB ? (verdict === false ? 'miss' : 'active') : seenB.has(id) ? 'hit' : 'idle'), 'p (left) · q (right)'), banner, note });
    const go = (a, b) => {
      if (verdict === false) return false;
      if (a == null && b == null) return true;
      curA = a; curB = b;
      if (a == null || b == null || A.nodes[a].val !== B.nodes[b].val) {
        verdict = false;
        snap({ text: a == null || b == null ? 'one side has a node the other lacks → false' : `${A.nodes[a].val} ≠ ${B.nodes[b].val} → false`, tone: 'miss' }, 'Shape or value differs: stop.');
        return false;
      }
      seenA.add(a); seenB.add(b);
      snap({ text: `${A.nodes[a].val} = ${B.nodes[b].val}`, tone: 'active' }, 'Same value here; now compare left with left and right with right.');
      return go(A.nodes[a].left, B.nodes[b].left) && go(A.nodes[a].right, B.nodes[b].right);
    };
    const ok = go(A.root, B.root);
    curA = curB = null;
    snap(ok ? { text: 'identical → true', tone: 'hit' } : { text: 'not the same tree', tone: 'miss' }, 'O(min(n, m)).');
    return frames;
  }

  function subtreeViz({ root, subRoot }) {
    const A = treeFrom(root), B = treeFrom(subRoot);
    const frames = [];
    const same = (a, b) => (a == null && b == null) || (a != null && b != null && A.nodes[a].val === B.nodes[b].val
      && same(A.nodes[a].left, B.nodes[b].left) && same(A.nodes[a].right, B.nodes[b].right));
    const under = (a, acc = new Set()) => { if (a != null) { acc.add(a); under(A.nodes[a].left, acc); under(A.nodes[a].right, acc); } return acc; };
    let found = null;
    const order = [];
    const walk = a => { if (a == null) return; order.push(a); walk(A.nodes[a].left); walk(A.nodes[a].right); };
    walk(A.root);
    frames.push({ graph: twoTrees(A, B, () => 'idle', () => 'note', 'root (left) · subRoot (right)'), banner: { text: 'try every node of root as a starting point', tone: 'note' },
                  note: 'At each node of root, run Same Tree against subRoot.' });
    for (const a of order) {
      const ok = same(a, B.root);
      const span = under(a);
      frames.push({ graph: twoTrees(A, B, id => (span.has(id) ? (ok ? 'hit' : id === a ? 'active' : 'inwin') : 'idle'), () => (ok ? 'hit' : 'note'), 'root (left) · subRoot (right)'),
                    banner: { text: ok ? `the subtree at ${A.nodes[a].val} matches → true` : `subtree at ${A.nodes[a].val} differs`, tone: ok ? 'hit' : 'idle' },
                    note: ok ? 'Every node and every missing child matches.' : 'Move on to the next node of root.' });
      if (ok) { found = a; break; }
    }
    if (found == null) frames.push({ ...frames[frames.length - 1], banner: { text: 'no match → false', tone: 'miss' }, note: 'O(n · m) worst case.' });
    return frames;
  }

  function lcaViz({ root, p, q }) {
    const T = treeFrom(root);
    const frames = [];
    const path = [];
    let cur = T.root;
    const isPQ = id => T.nodes[id].val === p || T.nodes[id].val === q;
    while (cur != null) {
      const v = T.nodes[cur].val;
      path.push(cur);
      const dir = p < v && q < v ? 'left' : p > v && q > v ? 'right' : null;
      frames.push({ tree: paintTree(T, id => (id === cur ? (dir ? 'active' : 'hit') : path.includes(id) ? 'inwin' : isPQ(id) ? 'note' : 'idle'), `BST · p = ${p}, q = ${q} in violet`),
                    banner: dir ? { text: `${p} and ${q} are both ${dir === 'left' ? 'smaller' : 'larger'} than ${v} → go ${dir}`, tone: 'active' }
                                : { text: `${v} splits them (or is one of them) → LCA = ${v}`, tone: 'hit' },
                    note: dir ? 'In a BST both nodes lie in that subtree, so the answer does too.' : 'The first node where p and q fall on different sides is the lowest common ancestor. O(height).' });
      if (!dir) break;
      cur = T.nodes[cur][dir];
    }
    return frames;
  }

  function goodNodesViz({ root }) {
    const T = treeFrom(root);
    const good = new Set(), seen = new Set();
    const frames = [];
    const go = (id, mx) => {
      if (id == null) return;
      const v = T.nodes[id].val;
      const ok = v >= mx;
      if (ok) good.add(id);
      seen.add(id);
      frames.push({ tree: paintTree(T, x => (x === id ? (ok ? 'hit' : 'miss') : good.has(x) ? 'hit' : seen.has(x) ? 'done' : 'idle'), 'tree · green = good'),
                    side: { title: `good · ${good.size}`, entries: [{ k: 'max on path', v: mx === -Infinity ? '−∞' : mx }] },
                    banner: { text: ok ? `${v} ≥ max ${mx === -Infinity ? '−∞' : mx} on the path → good` : `${v} < ${mx} → not good`, tone: ok ? 'hit' : 'miss' },
                    note: 'Carry the largest value seen from the root down to here; a node is good if nothing above it is bigger.' });
      go(T.nodes[id].left, Math.max(mx, v));
      go(T.nodes[id].right, Math.max(mx, v));
    };
    go(T.root, -Infinity);
    frames.push({ ...frames[frames.length - 1], banner: { text: `${good.size} good nodes`, tone: 'hit' }, note: 'One DFS: O(n).' });
    return frames;
  }

  function validateViz({ root }) {
    const T = treeFrom(root);
    const frames = [];
    const ok = new Set();
    let bad = null;
    const fmt = x => (x === Infinity ? '+∞' : x === -Infinity ? '−∞' : x);
    const go = (id, lo, hi) => {
      if (id == null || bad != null) return;
      const v = T.nodes[id].val;
      const inside = lo < v && v < hi;
      if (!inside) bad = id; else ok.add(id);
      frames.push({ tree: paintTree(T, x => (x === bad ? 'miss' : x === id ? 'active' : ok.has(x) ? 'hit' : 'idle'), 'BST check · every node carries a (low, high) window'),
                    banner: { text: inside ? `${v} in (${fmt(lo)}, ${fmt(hi)})` : `${v} is outside (${fmt(lo)}, ${fmt(hi)}) → invalid`, tone: inside ? 'active' : 'miss' },
                    note: inside ? 'Going left lowers the upper bound to this value; going right raises the lower bound.' : 'Comparing only with the parent would miss this: the bound came from an ancestor higher up.' });
      go(T.nodes[id].left, lo, v);
      go(T.nodes[id].right, v, hi);
    };
    go(T.root, -Infinity, Infinity);
    frames.push({ ...frames[frames.length - 1], banner: { text: bad == null ? 'valid BST' : 'not a valid BST', tone: bad == null ? 'hit' : 'miss' }, note: 'O(n).' });
    return frames;
  }

  function kthViz({ root, k }) {
    const T = treeFrom(root);
    const frames = [];
    const stack = [], visited = [];
    let cur = T.root;
    const snap = (hot, banner, note) => frames.push({
      tree: paintTree(T, id => (id === hot ? 'active' : visited.includes(id) ? 'hit' : stack.includes(id) ? 'inwin' : 'idle'), 'BST · in-order = sorted order'),
      row: row(visited.map(id => cell(T.nodes[id].val, 'hit')), `in-order so far (want #${k})`),
      row2: row(stack.length ? stack.map(id => cell(T.nodes[id].val, 'inwin')) : [cell('—', 'idle')], 'stack'),
      banner, note,
    });
    while (cur != null || stack.length) {
      while (cur != null) { stack.push(cur); cur = T.nodes[cur].left; }
      const id = stack.pop();
      visited.push(id);
      if (visited.length === k) { snap(id, { text: `#${k} in order: ${T.nodes[id].val}`, tone: 'hit' }, 'Stop as soon as the k-th node is visited: O(height + k).'); return frames; }
      snap(id, { text: `visit ${T.nodes[id].val} (#${visited.length})`, tone: 'active' }, 'Go as far left as possible, visit, then turn right.');
      cur = T.nodes[id].right;
    }
    return frames;
  }

  function buildTreeViz({ preorder, inorder }) {
    const T = { nodes: [], root: null };
    const frames = [];
    const pos = new Map(inorder.map((v, i) => [v, i]));
    let pre = 0;
    // attach children as they are built so the drawing grows in place
    const attach = (lo, hi, parent, side) => {
      if (lo > hi) return;
      const v = preorder[pre++];
      const id = T.nodes.length;
      T.nodes.push({ id, val: v, left: null, right: null });
      if (parent == null) T.root = id; else T.nodes[parent][side] = id;
      const m = pos.get(v);
      frames.push({
        tree: paintTree(T, x => (x === id ? 'active' : 'hit'), 'tree built so far'),
        row: row(preorder.map((x, i) => cell(x, i === pre - 1 ? 'active' : i < pre - 1 ? 'done' : 'idle')), 'preorder (next root)'),
        row2: row(inorder.map((x, i) => cell(x, i === m ? 'active' : i >= lo && i < m ? 'inwin' : i > m && i <= hi ? 'note' : 'idle')), 'inorder: left part (cyan) | right part (violet)'),
        banner: { text: `root ${v}: ${m - lo} node${m - lo === 1 ? '' : 's'} on its left, ${hi - m} on its right`, tone: 'active' },
        note: 'The next preorder value is the root of the current range; its position in inorder splits the range into left and right subtrees.',
      });
      attach(lo, m - 1, id, 'left');
      attach(m + 1, hi, id, 'right');
    };
    attach(0, inorder.length - 1, null, null);
    frames.push({ tree: paintTree(T, () => 'hit', 'rebuilt tree'), banner: { text: 'tree rebuilt', tone: 'hit' }, note: 'With a value → index map for inorder, each node costs O(1): O(n) total.' });
    return frames;
  }

  function maxPathViz({ root }) {
    const T = treeFrom(root);
    let best = -Infinity, at = null;
    return postOrderViz(T, (id, L = 0, R = 0) => {
      const v = T.nodes[id].val;
      const gl = Math.max(L, 0), gr = Math.max(R, 0);
      if (v + gl + gr > best) { best = v + gl + gr; at = id; }
      return { v: v + Math.max(gl, gr), banner: { text: `${v}: path bending here = ${v} + ${gl} + ${gr} = ${v + gl + gr} (best ${best})`, tone: v + gl + gr === best ? 'hit' : 'active' },
               note: `A negative branch is dropped (counted as 0). Upward, a path can use only one branch: return ${v} + max(${gl}, ${gr}) = ${v + Math.max(gl, gr)}.` };
    }, () => 'tree · label = value:gain passed up', (v, g) => `${v}:${g}`,
    (snap) => snap(null, { text: `maximum path sum ${best}`, tone: 'hit' }, 'One post-order pass: O(n).', new Set(at != null ? [at] : [])));
  }

  function codecTreeViz({ root }) {
    const T = treeFrom(root);
    const tokens = [];
    const frames = [];
    const seen = new Set();
    const ser = id => {
      if (id == null) { tokens.push('N'); return; }
      tokens.push(String(T.nodes[id].val));
      seen.add(id);
      frames.push({ tree: paintTree(T, x => (x === id ? 'active' : seen.has(x) ? 'hit' : 'idle'), 'serialize: preorder with N for empty children'),
                    row: row(tokens.map(tk => cell(tk, tk === 'N' ? 'done' : 'inwin')), 'wire string'),
                    banner: { text: `write ${T.nodes[id].val}`, tone: 'active' }, note: 'Writing an N for every missing child makes the shape recoverable from preorder alone.' });
      ser(T.nodes[id].left); ser(T.nodes[id].right);
    };
    ser(T.root);
    const R = { nodes: [], root: null };
    let i = 0;
    const de = (parent, side) => {
      const tk = tokens[i++];
      if (tk === 'N') return;
      const id = R.nodes.length;
      R.nodes.push({ id, val: +tk, left: null, right: null });
      if (parent == null) R.root = id; else R.nodes[parent][side] = id;
      frames.push({ tree: paintTree(R, x => (x === id ? 'active' : 'hit'), 'deserialize: same preorder, read back'),
                    row: row(tokens.map((t2, k) => cell(t2, k === i - 1 ? 'active' : k < i - 1 ? 'done' : 'idle')), 'wire string'),
                    banner: { text: `read ${tk} → new node`, tone: 'active' }, note: 'Consume tokens in the same order they were written; an N ends a branch.' });
      de(id, 'left'); de(id, 'right');
    };
    de(null, null);
    frames.push({ ...frames[frames.length - 1], banner: { text: 'round trip complete', tone: 'hit' }, note: 'Both directions are O(n).' });
    return frames;
  }

  /* ============================================ chapter 8: the rest */

  function kClosestViz({ points, k }) {
    const d = ([x, y]) => x * x + y * y;
    const h = makeHeap((a, b) => d(a) > d(b));     // max-heap of the k closest so far
    const frames = [];
    const lab = p => `${p[0]},${p[1]}`;
    const snap = (i, banner, note) => frames.push({
      tree: heapTree(h.a.map(lab), j => (j === 0 ? 'note' : 'idle'), `max-heap of the ${k} closest so far (top = farthest of them)`),
      row: row(points.map((p, j) => cell(`${lab(p)}`, j === i ? 'active' : j < i ? 'done' : 'idle')), 'points'),
      side: { title: 'distance²', entries: h.a.map(p => ({ k: lab(p), v: d(p) })) },
      banner, note,
    });
    points.forEach((p, i) => {
      if (h.a.length < k) { h.push(p); snap(i, { text: `push (${lab(p)}), d² = ${d(p)}`, tone: 'active' }, `Fewer than ${k} kept: just add it.`); return; }
      if (d(p) < d(h.a[0])) {
        const out = h.pop(); h.push(p);
        snap(i, { text: `(${lab(p)}) d² ${d(p)} beats the farthest kept (${lab(out)}, ${d(out)}) → swap`, tone: 'hit' }, 'The heap top is the worst of the k best; a closer point replaces it.');
      } else {
        snap(i, { text: `(${lab(p)}) d² ${d(p)} is no closer than ${d(h.a[0])} → skip`, tone: 'idle' }, 'Farther than every kept point.');
      }
    });
    snap(points.length, { text: `closest ${k}: ${h.a.map(lab).join(' · ')}`, tone: 'hit' }, `O(n log k). No square roots needed — comparing x² + y² is enough.`);
    return frames;
  }

  function kthLargestViz({ nums, k }) {
    const h = makeHeap((a, b) => a < b);
    const frames = [];
    nums.forEach((x, i) => {
      h.push(x);
      let popped = null;
      if (h.a.length > k) popped = h.pop();
      frames.push({
        tree: heapTree(h.a, j => (j === 0 ? 'note' : 'idle'), `min-heap of the ${k} largest so far`),
        row: row(nums.map((v, j) => cell(v, j === i ? 'active' : j < i ? 'done' : 'idle')), 'nums'),
        banner: popped == null ? { text: `push ${x}`, tone: 'active' } : { text: `push ${x}, pop the smallest (${popped})`, tone: popped === x ? 'idle' : 'hit' },
        note: `Keep exactly ${k} values; the smallest of them sits on top and is the current k-th largest.`,
      });
    });
    frames.push({ ...frames[frames.length - 1], banner: { text: `${k}-th largest = ${h.a[0]}`, tone: 'hit' }, note: 'O(n log k). Quickselect averages O(n).' });
    return frames;
  }

  function taskViz({ tasks, n }) {
    const counts = {};
    tasks.forEach(t => { counts[t] = (counts[t] || 0) + 1; });
    const h = makeHeap((a, b) => a[0] > b[0] || (a[0] === b[0] && a[1] < b[1]));
    Object.entries(counts).forEach(([t, c]) => h.push([c, t]));
    const cool = [];   // [readyTime, count, task]
    const timeline = [];
    const frames = [];
    let time = 0;
    while ((h.a.length || cool.length) && time < 40) {
      time++;
      let did = 'idle';
      if (h.a.length) {
        const [c, t] = h.pop();
        did = t;
        if (c > 1) cool.push([time + n, c - 1, t]);
      }
      timeline.push(did);
      if (cool.length && cool[0][0] === time) { const [, c, t] = cool.shift(); h.push([c, t]); }
      frames.push({
        tree: heapTree(h.a.map(([c, t]) => `${t}×${c}`), j => (j === 0 ? 'note' : 'idle'), 'max-heap: tasks by remaining count'),
        row: row(timeline.map((x, i) => cell(x === 'idle' ? '·' : x, i === timeline.length - 1 ? (x === 'idle' ? 'miss' : 'active') : x === 'idle' ? 'done' : 'inwin')), 'CPU timeline'),
        side: { title: `cooling (n = ${n})`, entries: cool.map(([r, c, t]) => ({ k: `${t}×${c}`, v: `ready at ${r + 1}` })) },
        banner: did === 'idle' ? { text: `t=${time}: everything is cooling → idle`, tone: 'miss' } : { text: `t=${time}: run ${did}`, tone: 'active' },
        note: 'Always run the task with the most copies left — it is the one most likely to force idles later. After running, it waits n intervals before rejoining the heap.',
      });
    }
    frames.push({ ...frames[frames.length - 1], banner: { text: `${timeline.length} intervals`, tone: 'hit' }, note: 'Closed form: max(len(tasks), (maxCount − 1)(n + 1) + numberOfTasksWithMaxCount).' });
    return frames;
  }

  function twitterViz({ ops, args }) {
    const tweets = {}, follows = {};
    let clock = 0;
    const frames = [];
    for (let k = 1; k < ops.length; k++) {
      const a = args[k];
      if (ops[k] === 'postTweet') {
        (tweets[a[0]] = tweets[a[0]] || []).push([clock++, a[1]]);
        frames.push({ row: row(Object.entries(tweets).map(([u, ts]) => cell(`u${u}: ${ts.map(t => t[1]).join(',')}`, String(u) === String(a[0]) ? 'active' : 'idle')), 'tweets per user (oldest → newest)'),
                      banner: { text: `user ${a[0]} posts tweet ${a[1]}`, tone: 'active' }, note: 'Each user keeps their own list, already in time order.' });
      } else if (ops[k] === 'follow' || ops[k] === 'unfollow') {
        follows[a[0]] = follows[a[0]] || new Set();
        if (ops[k] === 'follow') follows[a[0]].add(a[1]); else follows[a[0]].delete(a[1]);
        frames.push({ row: row([...follows[a[0]]].map(f => cell(`u${f}`, 'inwin')).concat(follows[a[0]].size ? [] : [cell('—', 'idle')]), `user ${a[0]} follows`),
                      banner: { text: `${a[0]} ${ops[k]}s ${a[1]}`, tone: 'inwin' }, note: 'A set of followees per user.' });
      } else {
        const who = [a[0], ...(follows[a[0]] || [])];
        const h = makeHeap((x, y) => x[0] > y[0]);
        who.forEach(u => { const ts = tweets[u] || []; if (ts.length) h.push([...ts[ts.length - 1], u, ts.length - 1]); });
        const feed = [];
        while (h.a.length && feed.length < 10) {
          const [t, id, u, i] = h.pop();
          feed.push(id);
          if (i > 0) h.push([...tweets[u][i - 1], u, i - 1]);
        }
        frames.push({ row: row(feed.length ? feed.map(id => cell(id, 'hit')) : [cell('∅', 'idle')], `news feed for user ${a[0]} (newest first)`),
                      side: { title: 'merged from', entries: who.map(u => ({ k: `u${u}`, v: (tweets[u] || []).map(t => t[1]).join(',') || '—' })) },
                      banner: { text: `getNewsFeed(${a[0]}) → [${feed.join(', ')}]`, tone: 'hit' },
                      note: 'Merge the newest end of each followed user\'s list with a max-heap on time, stopping at 10: O(f log f) for f followees.' });
      }
    }
    return frames;
  }

  function medianStreamViz({ nums }) {
    const lo = makeHeap((a, b) => a > b), hi = makeHeap((a, b) => a < b);
    const frames = [];
    nums.forEach((x, i) => {
      lo.push(x);
      hi.push(lo.pop());
      if (hi.a.length > lo.a.length) lo.push(hi.pop());
      const med = lo.a.length > hi.a.length ? lo.a[0] : (lo.a[0] + hi.a[0]) / 2;
      frames.push({
        row: row(lo.a.length ? lo.a.map((v, j) => cell(v, j === 0 ? 'note' : 'inwin')) : [cell('—', 'idle')], 'lower half · max-heap (top = largest of the small ones)'),
        row2: row(hi.a.length ? hi.a.map((v, j) => cell(v, j === 0 ? 'note' : 'idle')) : [cell('—', 'idle')], 'upper half · min-heap (top = smallest of the big ones)'),
        side: { title: 'stream', entries: [{ k: 'added', v: nums.slice(0, i + 1).join(',') }, { k: 'median', v: med, tone: 'hit' }] },
        banner: { text: `addNum(${x}) → median ${med}`, tone: 'hit' },
        note: 'Push into the low heap, move its top to the high heap, and move one back if the high side got bigger. The low side holds the extra element when the count is odd.',
      });
    });
    return frames;
  }

  return {
    'hashing': hashingPattern,
    'bits': bitsPattern,
    'geometry': geometryPattern,
    'intervals': intervalsPattern,
    'greedy': greedyPattern,
    'dp-2d': dp2d,
    'dp-1d': dp1d,
    'dijkstra': dijkstraPattern,
    'graph-bfs': graphBfs,
    'trie': triePattern,
    'backtrack-tree': backtrackTree,
    'heap': withModes(heapPattern, { kclosest: kClosestViz, kth: kthLargestViz, tasks: taskViz, twitter: twitterViz, median: medianStreamViz }),
    'tree-traversal': withModes(treeTraversal, { invert: invertViz, depth: depthViz, diameter: diameterViz, balanced: balancedViz,
      same: sameViz, subtree: subtreeViz, lca: lcaViz, good: goodNodesViz, validate: validateViz, kth: kthViz,
      build: buildTreeViz, maxpath: maxPathViz, codec: codecTreeViz }),
    'linked-list': withModes(linkedList, { merge: mergeTwoViz, reorder: reorderViz, nth: nthViz, random: randomCopyViz,
                                           add: addTwoViz, dup: duplicateViz, lru: lruViz, mergek: mergeKViz, kgroup: kGroupViz }),
    'binary-search': withModes(binarySearch, { matrix: matrixSearchViz, koko: kokoViz, rotated: rotatedSearchViz, timemap: timeMapViz, median: medianViz }),
    'hash-set-scan': hashSetScan,
    'hash-map-complement': hashMapComplement,
    'char-count': charCount,
    'prefix-suffix': prefixSuffix,
    'bucket-count': bucketCount,
    'two-pointer': withModes(twoPointer, { threesum: threeSumViz, container: containerViz, rain: rainViz }),
    'sliding-window': withModes(slidingWindow, { stock: stockViz, replace: replaceViz, perm: permViz, minwin: minWindowViz, maxwin: maxWindowViz }),
    'stack-scan': withModes(stackScan, { minstack: minStackViz, rpn: rpnViz, fleet: fleetViz, histogram: histogramViz }),
  };
})();

window.VIZ_PATTERNS = VIZ_PATTERNS;
