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

  return {
    'trie': triePattern,
    'backtrack-tree': backtrackTree,
    'heap': heapPattern,
    'tree-traversal': treeTraversal,
    'linked-list': linkedList,
    'binary-search': binarySearch,
    'hash-set-scan': hashSetScan,
    'hash-map-complement': hashMapComplement,
    'char-count': charCount,
    'prefix-suffix': prefixSuffix,
    'bucket-count': bucketCount,
    'two-pointer': twoPointer,
    'sliding-window': slidingWindow,
    'stack-scan': stackScan,
  };
})();

window.VIZ_PATTERNS = VIZ_PATTERNS;
