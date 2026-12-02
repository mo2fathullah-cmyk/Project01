// List lines whose caption wording drifts from the spoken text (numbers/symbols ignored): node cap_audit.js set03
global.window = {}; require(require('path').resolve(process.argv[2], 'spec.js'));
const norm = s => s.toLowerCase().replace(/\*/g, '').replace(/[^a-z\s]/g, ' ').split(/\s+/).filter(w => w.length > 2 && !/^(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|point|zero|percent|kilowatt|kilowatts|hours|hour|kilograms|ringgit|and|the|times|divided|equals|per)$/.test(w));
window.SPEC.lines.forEach(l => { if (!l.cap) return; const a = new Set(norm(l.text)), b = norm(l.cap);
  const miss = b.filter(w => !a.has(w)); if (miss.length >= 2) console.log(l.id, '| CAP:', l.cap.replace(/\*/g, ''), '\n   | VO :', l.text); });
