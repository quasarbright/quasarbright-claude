// Samples how elements on a web page move, one row per drawn frame, for motion-graph.mjs.
//   node sample-page.cjs <url> '{"card": ".card"}' <seconds> motion.json ["js to run first, such as a click"] [times slower]
// It steps the page's clock itself (requestAnimationFrame, performance.now, CSS animations and transitions), so a slow
// machine gives the same numbers as a fast one. That also means it can't see frames dropped by slow code.
// For a canvas or 3D scene, sample the game's own objects instead (see SKILL.md).
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const [url, selectors, seconds, output, first = '', slower = 1] = process.argv.slice(2);
  if (!output) { console.error('usage: node sample-page.cjs <url> <selectors json> <seconds> <motion.json> [js] [times slower]'); process.exit(2); }
  const names = JSON.parse(selectors), dt = 1 / 60 / slower;
  const browser = await chromium.launch({ args: ['--mute-audio'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.on('pageerror', (e) => console.error('page error:', e.message));
  await page.addInitScript(() => {
    let now = 0, id = 0, queue = new Map();
    const started = new Map();
    performance.now = () => now;
    window.requestAnimationFrame = (f) => { queue.set(++id, f); return id; };
    window.cancelAnimationFrame = (i) => queue.delete(i);
    window.stepClock = (ms) => {
      now += ms;
      const due = queue; queue = new Map();
      for (const f of due.values()) f(now);
      for (const a of document.getAnimations()) {
        if (!started.has(a)) { a.pause(); started.set(a, now); }
        const at = now - started.get(a);
        if (at >= a.effect.getComputedTiming().endTime) a.finish(); else a.currentTime = at;
      }
    };
  });
  await page.goto(url);
  await page.evaluate(() => { for (let i = 0; i < 30; i++) stepClock(1000 / 60); });
  if (first) await page.evaluate(first);
  const tracks = {};
  for (let i = 0; i < seconds / dt; i++) {
    const row = await page.evaluate(([names, ms]) => {
      if (ms) stepClock(ms);
      const out = {};
      for (const [name, selector] of Object.entries(names)) {
        const el = document.querySelector(selector);
        if (!el) throw new Error(`nothing matches ${selector}`);
        const r = el.getBoundingClientRect();
        out[`${name} place`] = [r.x + r.width / 2, r.y + r.height / 2];
        out[`${name} size`] = [r.width, r.height];
        out[`${name} opacity`] = +getComputedStyle(el).opacity;
      }
      return out;
    }, [names, i ? dt * 1000 : 0]);
    for (const k in row) (tracks[k] ??= []).push(row[k]);
  }
  fs.writeFileSync(output, JSON.stringify({ dt, tracks }));
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
