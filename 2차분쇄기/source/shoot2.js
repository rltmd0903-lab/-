const { chromium } = require('playwright');
(async () => {
  const [inp, out, sc] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: +sc });
  await p.goto('file://' + inp, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out + '.png', clip: {x:0,y:0,width:1587.4,height:1122.5} });
  await p.pdf({ path: out + '.pdf', width: '420mm', height: '297mm', printBackground: true, pageRanges: '1' });
  await b.close();
})();
