# spec.js reference (lecture engine `lecture.js`)

Two full real examples: `assets/spec_example_W8-1.js` (yellow theme, every scene type) and
`assets/spec_example_W9-5.js` (aqua theme, integrated case). Read one before writing a new set.

## Top level

```js
window.SPEC = {
  set: 5,                                   // number inside the week (1–5)
  course: 'MMJ46102 Design for Sustainability · Week 9',
  kicker: 'WEEK 9 · PROTOTYPING & WASTEWATER',
  sets: ['Title 1', 'Title 2', 'Title 3', 'Title 4', 'Title 5'],   // the week's five set titles
  theme: {bg1, bg2, ink, muted, acc, acc2, card, border, hl, capbg, chip, chipink, ray, deco},
  energy: [{from: '05', to: '06', lead: .3}, {from: '42', to: 'END'}],   // energy-music windows (line ids)
  lines: [ {id: '01', text: 'spoken words', cap: 'caption with *highlight*', pause: .3, emo: .8}, ... ],
  scenes: [ {at: '01', type: 'grid', ...}, ... ],   // a scene starts at line `at`, ends when the next starts
};
```

Timing anywhere: `at` (line id) + optional `fr` (0–1 fraction of that line) + `dt` (seconds).
Positions: `box: [left, top, width(, height)]` in px on the 1920×1080 page. Captions sit at the bottom
(~y 960), the header strip is the top ~220 px. Text fields accept HTML (`<em>` = accent colour,
`<b>`, `<small>`, `<br>`) and `*word*` markdown bold in captions and points.
`type` can be an array to combine two scene types on one page, e.g. `['flow', 'grid']`.

Extras usable on most scenes: `stamps: [{t, at, fr, x, y, rot, color}]` (rubber-stamp label),
`pics: [{img, box, mo: 'spinzoom'|'tour', at, bg}]`, `tilt: 1`, `big: 1`, `mid: 1`.

## The 12 scene types

```js
// title: "Week N · SET n" card with the five-set chip row
{at: '06', type: 'title', sub: 'Chapter 5 · Circular economy, prototyping and wastewater management'}

// grid: cards revealed one by one
{at: '13', type: 'grid', head: '<em>Three</em> big problems', cols: 3, box: [110, 285, 1700], tilt: 1, big: 1,
 items: [{ic: '💸', h: '1 · Wastes <em>value</em>', d: 'Materials ... <b>all lost</b>', at: '14', fr: .1, style: 'border-color:#E0241B'}, ...]}

// key: KEY POINT / DEFINITION card
{at: '22', type: 'key', label: 'DEFINITION · CIRCULAR ECONOMY', burst: 1,
 t: 'Keep products ... <em>in use</em> ...', foot: [{t: '📏 ISO 59004:2024: ...', at: '25'}]}

// quiz: Pause & Try with countdown ring and answers
{at: '48', type: 'quiz', q: 'For each pair, which keeps MORE value?', qBox: [110, 230, 1400],
 cd: {at: '49', secs: 10}, ringPos: [1590, 205], cols: 4, box: [90, 480, 1740],
 items: [{h: 'A', d: '<b>Shred</b> ... or <b>replace</b> ...?', ans: 'Replace ✓', ansAt: '51', at: '48', fr: .45}, ...]}

// pics: figure with a camera tour (zoom/pan per line)
{at: '26', type: 'pics', head: '<em>Linear</em> vs <em>circular</em>',
 pics: [{img: 'f1.png', box: [180, 225, 1560, 741], mo: 'tour', at: '26', bg: '#fff',
         tour: [{at: '26', fr: .3, s: 1, x: .5, y: .5, r: 0}, {at: '27', fr: .05, s: 1.85, x: .235, y: .36, r: -2}]}]}

// flow: arrow chain of steps (bad: 1 = red)
{at: '01', type: 'flow', head: 'Found too <em>late</em>', box: [110, 320, 1700],
 steps: [{ic: '🏭', h: 'STEEL MOULDS<br><small>already bought</small>', at: '01', fr: .5}, ..., {ic: '💥', h: 'SNAP!', at: '03', bad: 1}]}

// loop: rotating wheel of nodes around a centre label
{at: '28', type: 'loop', head: 'The <em>circular</em> model keeps value in the loop', center: 'Value stays<br>in the loop',
 nodes: [{ic: '✏️', h: 'DESIGN', d: 'for a long life', at: '28', fr: .2}, ...]}

// bignum: count-up statistic + side notes
{at: '18', type: 'bignum', head: 'How <em>big</em> is the problem?',
 num: {v: 6.9, dec: 1, suf: '%', at: '19', fr: .45, label: 'of the world\'s materials ...', src: 'Circularity Gap Report 2025'},
 side: [{t: '♻️ <b>Secondary</b> = recycled or recovered', at: '20'}, {t: '...', at: '21', hl: 1}]}

// calc: worked example (given chips, then step lines)
{at: '24', type: 'calc', head: '🧮 Worked example: ...', givenBox: [110, 235, 1700],
 given: [{v: '800 kg', k: 'profiles per shift', at: '25'}, ...], stepsBox: [110, 415, 1700],
 steps: [{n: 'a', x: 'Recovery rate = 135 ÷ 180 × 100 = <b>75%</b>', at: '30', fr: .2, hl: 1}, ...]}

// points: bullet list (often beside a picture)
{at: '01', type: 'points', head: 'Still works… so why is it in the <em>bin</em>?', box: [860, 270, 900],
 pics: [{img: 'drill_glued.jpg', box: [150, 250, 560, 625], mo: 'spinzoom', at: '01'}],
 pts: [{b: '⚙️', e: 1, t: 'Motor: *works*', at: '02', fr: .1}, ...]}

// timeline: dated events on a line
{at: '08', type: 'timeline', head: 'The rules on <em>one timeline</em>', tlBox: [90, 560, 1740],
 events: [{yr: '2026', ic: '📦', h: 'EPR packaging', d: '*voluntary*', at: '12', fr: .1}, ..., {..., hl: 1}]}

// bars: horizontal bar chart (segments allowed)
{at: '22', type: 'bars', head: 'Three options',
 bars: {title: 'Relative footprint (option 1 = 100)', box: [180, 250, 1560], max: 130, at: '22', fr: .5,
        items: [{lb: '1 · Discharge', segs: [[100, '#8A94B8']], vl: '100', at: '23', fr: .1}, ...]}}
```

Notes on screen (`ins`/`outs` in loop/flow scenes, `side`, `foot`) must stay on one line at 1920 px;
if a note wraps to two lines it can be covered by the next note. Shorten the words, don't shrink the font.
