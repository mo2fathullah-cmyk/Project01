// Render poster.html to PNG after fonts load, and report layout problems.
// Usage: node render_poster.js <poster.html> <out.png> [deviceScaleFactor=2] [width=1414] [height=2000]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [, , src, out, dsf = '2', w = '1414', h = '2000'] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dsf });
  await p.goto('file://' + path.resolve(src), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const report = await p.evaluate(() => {
    const o = [];
    const foot = document.querySelector('.foot');
    const grid = document.querySelector('.grid');
    if (foot && grid) {
      const gb = grid.getBoundingClientRect().bottom, ft = foot.getBoundingClientRect().top;
      o.push(`cards bottom ${Math.round(gb)} / footer top ${Math.round(ft)}` + (gb > ft ? '  <-- OVERLAP: shrink card text' : ''));
    }
    document.querySelectorAll('.col').forEach((c, i) => {
      const last = c.lastElementChild.getBoundingClientRect().bottom, cb = c.getBoundingClientRect().bottom;
      if (last > cb + 1) o.push(`column ${i} content overflows by ${Math.round(last - cb)}px`);
    });
    const n = document.querySelector('.name'), y = document.querySelector('.year');
    if (n && y) { const a = n.getBoundingClientRect().right, bb = y.getBoundingClientRect().left; o.push(`wordmark right ${Math.round(a)} / year box left ${Math.round(bb)}` + (a > bb ? '  <-- OVERLAP' : '')); }
    return o;
  });
  console.log(report.join('\n'));
  await p.screenshot({ path: out });
  await b.close();
  console.log('saved', out);
})();
