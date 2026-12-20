import puppeteer from '/Users/yheng/.local/browser-ops/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';
const browser = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--no-sandbox'] });
const page = await browser.newPage();
await page.setViewport({ width: 1440, height: 900 });
await page.goto('file:///tmp/l2-20261219/runs/hallmark/claude_code/work/index.html', { waitUntil: 'networkidle0' });
const res = await page.evaluate(() => {
  const vis = (e) => { const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0 && parseFloat(cs.opacity) !== 0; };
  const words = [];
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = tw.nextNode())) {
    const p = n.parentElement; if (!p || !vis(p) || p.closest('script, style, noscript, svg, [data-slot], [data-credits]')) continue;
    const t = n.textContent.trim(); if (!t) continue;
    const pr = p.getBoundingClientRect(); const c = t.split(/\s+/).filter((w) => /[A-Za-z]{2,}/.test(w)).length; if (c) words.push({ top: Math.round(pr.top + scrollY), bottom: Math.round(pr.bottom + scrollY), c, t: t.slice(0, 26) });
  }
  return words;
});
const y = Number(process.argv[2] || 2800);
console.log(res.filter(x => x.bottom > y && x.top < y + 900).map(x => `${x.top}-${x.bottom} ${x.c}:${x.t}`).join('\n'));
await browser.close();
