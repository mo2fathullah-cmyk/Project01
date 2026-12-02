// Print one review time per scene (mid-scene, on the estimated timeline used before the voice exists): node scene_times.js set03
global.window = {}; require(require('path').resolve(process.argv[2], 'spec.js'));
const S = window.SPEC, L = S.lines, IDX = {}; L.forEach((l, i) => IDX[l.id] = i);
let T = [], t = .6; L.forEach(l => { const d = Math.max(1.2, l.text.split(/\s+/).length / 2.7); T.push([t, t + d]); t += d + .6 + (l.pause || 0); });
const out = S.scenes.map((s, i) => { const a = IDX[s.at], b = i + 1 < S.scenes.length ? IDX[S.scenes[i + 1].at] - 1 : L.length - 1; return (T[b][1] - .2).toFixed(1); });
console.log(out.join(','));
