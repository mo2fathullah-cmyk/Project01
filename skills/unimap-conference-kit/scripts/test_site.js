// Mobile / desktop check for the built site: horizontal overflow, JS errors, floating button.
// Usage: node test_site.js <index.html> [screenshot_dir]
const { chromium, devices } = require('playwright');
const path = require('path');
(async () => {
  const file = 'file://' + path.resolve(process.argv[2]);
  const shots = process.argv[3];
  const b = await chromium.launch();
  const cfgs = [['desktop', { viewport: { width: 1366, height: 860 } }], ['iphone-se', devices['iPhone SE']], ['iphone-14-pro-max', devices['iPhone 14 Pro Max']], ['pixel-7', devices['Pixel 7']], ['galaxy-s9', devices['Galaxy S9+']], ['iphone-landscape', devices['iPhone 13 landscape']]];
  let fail = 0;
  for (const [n, c] of cfgs) {
    const ctx = await b.newContext(c); const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(file); await p.waitForTimeout(400);
    const tabs = await p.$$eval('.tab', t => t.map(x => x.dataset.tab));
    for (const tab of tabs) {
      await p.goto(file + '#' + tab); await p.waitForTimeout(500);
      const r = await p.evaluate(() => {
        const w = document.documentElement.clientWidth;
        const wide = [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > w + 1 && !e.closest('.tablist,.ghost'); }).map(e => (e.className || e.tagName).toString()).slice(0, 4);
        return { sw: document.documentElement.scrollWidth, w, wide };
      });
      const fab = [];
      for (const y of [0, .5, 1]) {
        await p.evaluate(y => scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * y), y); await p.waitForTimeout(120);
        fab.push(await p.evaluate(() => { const f = document.querySelector('.fab'); if (!f) return 'none'; const r = f.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth ? 'ok' : 'off'; }));
      }
      const bad = r.sw > r.w || r.wide.length || errs.length || fab.some(x => x !== 'ok');
      if (bad) fail++;
      console.log(`${bad ? 'FAIL' : 'ok  '} ${n.padEnd(18)} #${tab.padEnd(12)} width ${r.sw}/${r.w} fab ${fab.join(',')} ${r.wide.join(' ')} ${errs.join(';')}`);
      if (shots) await p.screenshot({ path: path.join(shots, `${n}-${tab}.png`), fullPage: true });
    }
    await ctx.close();
  }
  await b.close();
  console.log(fail ? `${fail} problem(s)` : 'all checks passed');
})();
