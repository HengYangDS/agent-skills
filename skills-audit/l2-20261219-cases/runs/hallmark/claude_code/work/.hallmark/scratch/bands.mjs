import puppeteer from '/Users/yheng/.local/browser-ops/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';
import { readFileSync } from 'node:fs';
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
    const pr = p.getBoundingClientRect(); const c = t.split(/\s+/).filter((w) => /[A-Za-z]{2,}/.test(w)).length; if (c) words.push({ top: pr.top + scrollY, bottom: pr.bottom + scrollY, c, t: t.slice(0, 30) });
  }
  const H = document.documentElement.scrollHeight;
  const out = [];
  for (let y = 0; y < H; y += 50) {
    const w = Math.round(words.reduce((a, x) => { const h = Math.max(1, x.bottom - x.top); const ov = Math.max(0, Math.min(x.bottom, y + 900) - Math.max(x.top, y)); return a + x.c * Math.min(1, ov / h); }, 0));
    out.push([y, w]);
  }
  return { H, out, words };
});
const top = res.out.slice().sort((a, b) => b[1] - a[1]).slice(0, 6);
console.log('H', res.H, 'top bands', JSON.stringify(top));
for (const [y, w] of top.slice(0, 2)) {
  console.log('--- band', y, w);
  console.log(res.words.filter(x => x.bottom > y && x.top < y + 900).map(x => `${x.c}:${x.t}`).join(' | '));
}
await browser.close();
