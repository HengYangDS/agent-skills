import puppeteer from '/Users/yheng/.local/browser-ops/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';
const browser = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--no-sandbox', '--use-gl=angle', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage();
const errs = [];
page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
await page.setViewport({ width: 1440, height: 900 });
await page.goto('file:///tmp/l2-20261219/runs/hallmark/claude_code/work/index.html', { waitUntil: 'networkidle0' });
const r = await page.evaluate(async () => {
  const vis = (sel) => [...document.querySelectorAll(sel)].filter(e => getComputedStyle(e).display !== 'none').length;
  const before = { p1: vis('.panel--1'), p2: vis('.panel--2') };
  document.querySelector('label[for="trade-2"]').click();
  await new Promise(r => setTimeout(r, 300));
  const after = { p1: vis('.panel--1'), p2: vis('.panel--2'), checked: document.querySelector('input[name=trade]:checked').id };
  const c = document.querySelector('#air');
  return { before, after, canvas: c ? [c.width, c.height] : null };
});
console.log(JSON.stringify(r), 'errors:', errs.length ? errs : 'none');
// 375 menu
await page.setViewport({ width: 375, height: 812 });
await page.reload({ waitUntil: 'networkidle0' });
const m = await page.evaluate(() => {
  const links = document.querySelector('.bar__links');
  const hidden0 = getComputedStyle(links).display === 'none' || links.getBoundingClientRect().height === 0;
  document.querySelector('.bar__menu').click();
  return { hidden0, linksRect: links.getBoundingClientRect().toJSON(), vis: getComputedStyle(links).visibility };
});
console.log('menu', JSON.stringify(m));
await browser.close();
