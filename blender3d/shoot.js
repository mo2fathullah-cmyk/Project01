// node shoot.js DIR name1 name2 ... -> DIR/name_2x.png
const { chromium } = require('playwright');
(async () => {
  const [dir, ...names] = process.argv.slice(2);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  for (const n of names) {
    await pg.goto('file://' + require('path').resolve(dir, n + '.html'));
    await pg.evaluate(() => document.fonts.ready);
    await pg.waitForTimeout(300);
    await pg.screenshot({ path: `${dir}/${n}_2x.png` });
    console.log('shot', n);
  }
  await b.close();
})();
