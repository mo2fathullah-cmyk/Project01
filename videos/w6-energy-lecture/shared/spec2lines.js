// Write audio/lines.json and audio/cues_base.json from <set>/spec.js (one tiny base slot per line, so the voice sets all timing).
//   node shared/spec2lines.js set01
const fs = require('fs'), path = require('path'); global.window = {};
const dir = process.argv[2]; require(path.resolve(dir, 'spec.js'));
const L = window.SPEC.lines.map((l, i) => Object.assign({id: l.id, t: +(i * .01).toFixed(2), end: +((i + 1) * .01).toFixed(2), text: l.text}, l.pause ? {pause: l.pause} : {}, l.emo ? {emo: l.emo} : {}));
fs.mkdirSync(path.join(dir, 'audio'), {recursive: true});
fs.writeFileSync(path.join(dir, 'audio/lines.json'), '[\n' + L.map(l => ' ' + JSON.stringify(l)).join(',\n') + '\n]\n');
fs.writeFileSync(path.join(dir, 'audio/cues_base.json'), JSON.stringify({base: +(L.length * .01).toFixed(2)}));
console.log(dir, L.length, 'lines,', L.reduce((a, l) => a + l.text.split(/\s+/).length, 0), 'words');
