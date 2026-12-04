// usage: node shoot.js in.html out_base widthPx heightPx scale [pdf]
const { chromium } = require('playwright');
(async () => {
  const [inp, out, w, h, sc, pdf] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +sc });
  await p.goto('file://' + inp, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  await p.screenshot({ path: out + '.png', fullPage: false });
  if (pdf) await p.pdf({ path: out + '.pdf', width: w + 'px', height: h + 'px', printBackground: true, pageRanges: pdf === 'all' ? '' : '1' });
  await b.close();
})();
