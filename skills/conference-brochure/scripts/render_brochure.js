// Render a multi-page A4 brochure (HTML with one <section class="page"> per page) to
//   1) a print PDF (A4, backgrounds on, links kept clickable), and
//   2) one PNG per page at 3x (about 1786 x 2526 px), for JPG export and visual checks.
// It also prints a fit report: how many px each page overflows (must be 0) and any
// element that sticks out of its page. Fix every non-zero number before showing the user.
//
// Usage: node render_brochure.js <brochure.html> <out.pdf> [png-dir]
// Needs Playwright with Chromium (pre-installed in the cloud container).
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [html, pdf, dirArg] = process.argv.slice(2);
  if (!html || !pdf) { console.error('usage: node render_brochure.js <brochure.html> <out.pdf> [png-dir]'); process.exit(1); }
  const dir = dirArg || path.dirname(path.resolve(pdf));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 3 });
  await p.goto('file://' + path.resolve(html));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  await p.pdf({ path: path.resolve(pdf), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await p.emulateMedia({ media: 'print' });
  await p.addStyleTag({ content: 'html,body{background:#fff}.page{margin:0}' });
  const pages = await p.$$('.page');
  for (let i = 0; i < pages.length; i++) await pages[i].screenshot({ path: path.join(dir, `page${i + 1}.png`) });
  const report = await p.evaluate(() => [...document.querySelectorAll('.page')].map((pg, i) => {
    const r = pg.getBoundingClientRect();
    const out = [];
    pg.querySelectorAll('*').forEach(e => {
      const q = e.getBoundingClientRect();
      if (!q.width || !q.height) return;
      if (q.right > r.right + 1 || q.bottom > r.bottom + 1 || q.left < r.left - 1)
        out.push((e.className || e.tagName) + ' +' + Math.round(Math.max(q.right - r.right, q.bottom - r.bottom, r.left - q.left)) + 'px');
    });
    const inner = [...pg.querySelectorAll('.body')].map(x => x.scrollHeight - x.clientHeight);
    return { page: i + 1, overflow: pg.scrollHeight - pg.clientHeight, bodyOverflow: inner, outside: out.slice(0, 8) };
  }));
  report.forEach(x => console.log(JSON.stringify(x)));
  console.log(`saved ${pdf} and ${pages.length} PNG page(s) in ${dir}`);
  await b.close();
})();
