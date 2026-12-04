// Print the page's auto-generated sound-effect cues (voiced timeline) as JSON:  node dump_cues.js <set>/index.html
const {chromium} = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  p.on('pageerror', e => console.error('PAGE ERROR:', e.message));
  await p.goto('file://' + path.resolve(process.argv[2])); const dur = await p.evaluate(() => window.ready);
  const c = await p.evaluate(() => window.SFX_CUES); c.duration = dur; c.energy = await p.evaluate(() => window.MUSIC_ENERGY || []); console.log(JSON.stringify(c)); await b.close(); })();
