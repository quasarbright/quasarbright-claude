// Graphs an animation's values over time and lists what isn't smooth. No dependencies.
//   node motion-graph.mjs motion.json graph.svg
// motion.json: { dt, tracks: { name: [number or [x, y, ...], one per drawn frame] }, marks: { label: frame } }
// dt is the seconds of animation per frame (default 1/60). marks is optional.
// Each track gets its values, its speed below them, and:
//   steps   it holds still and moves again, over and over
//   pulses  the speed surges and sags at an even beat: a slower clock hidden under easing
//   jumps   one frame moves several times further than the frames around it
//   stalls  it stands still for a while (shaded; only a fault if you didn't mean it)
// It judges timing only. A wrong pose that moves smoothly passes.
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const NEAR = 7; // frames looked at on each side
const list = (v) => (Array.isArray(v) ? v : [v]);
const distance = (a, b) => Math.hypot(...a.map((n, k) => n - b[k]));

// A quaternion and its negative are the same rotation, so a sign flip between frames is not a jump.
function steady(values) {
  const out = values.map(list);
  const isQuaternion = out.every((v) => v.length === 4 && Math.abs(Math.hypot(...v) - 1) < 0.01);
  if (!isQuaternion) return out;
  for (let i = 1; i < out.length; i++) {
    if (out[i].reduce((sum, n, k) => sum + n * out[i - 1][k], 0) < 0) out[i] = out[i].map((n) => -n);
  }
  return out;
}

export function faults(values, { still = 0.12, jump = 3.5, small = 1e-3 } = {}) {
  const v = steady(values);
  const move = v.slice(1).map((now, i) => distance(now, v[i]));
  const n = move.length;
  const out = { steps: [], jumps: [], pulses: [], stalls: [], move };
  const top = [...move].sort((a, b) => a - b)[Math.floor(n * 0.98)] || 0;
  const floor = Math.max(small, top * 0.02); // moves under this are too small to see

  for (let i = 1; i < n - 1; i++) {
    const before = move.slice(Math.max(0, i - NEAR), i), after = move.slice(i + 1, i + 1 + NEAR);
    const near = [...before, move[i], ...after].sort((a, b) => a - b);
    const most = near.at(-1), usual = near[Math.floor(near.length * 0.7)];
    if (most < floor) continue;
    if (move[i] > jump * Math.max(usual, floor) && move[i] >= move[i - 1] && move[i] >= move[i + 1]) out.jumps.push(i + 1);
    if (move[i] < still * most && Math.max(...before) > most * 0.4 && Math.max(...after) > most * 0.4) out.steps.push(i + 1);
  }

  const peaks = [];
  for (let i = 1, low = move[0]; i < n - 1; i++) {
    low = Math.min(low, move[i]);
    if (move[i] <= floor || move[i] <= move[i - 1] || move[i] < move[i + 1]) continue;
    const dip = Math.min(...move.slice(i + 1, i + 9));
    if (dip < move[i] * 0.8 && low < move[i] * 0.8) { peaks.push(i); low = move[i + 1]; }
  }
  for (let i = 0; i < peaks.length; i++) {
    const run = [peaks[i]], gap = peaks[i + 1] - peaks[i];
    while (gap > 1 && gap < 13 && Math.abs(peaks[i + 1] - peaks[i] - gap) <= 1) run.push(peaks[++i]);
    if (run.length >= 4) out.pulses.push([run[0] + 1, run.at(-1) + 1, (run.at(-1) - run[0]) / (run.length - 1)]);
  }

  for (let i = 0, from = -1; i <= n; i++) {
    const quiet = i < n && move[i] <= top * 0.01;
    if (quiet && from < 0) from = i;
    if (!quiet && from >= 0) { if (from > 0 && i < n && i - from >= 5) out.stalls.push([from, i]); from = -1; }
  }
  return out;
}

const escape = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

export function graph({ dt = 1 / 60, tracks, marks = {} }) {
  const W = 1200, ROW = 150, LEFT = 205, INKS = ['#ff9d5c', '#7fd6ff', '#b9f28a', '#d9a6ff'], BAD = '#ff7d8f';
  const names = Object.keys(tracks), wide = W - LEFT - 20;
  const frames = Math.max(...names.map((k) => tracks[k].length));
  const X = (i) => LEFT + wide * i / Math.max(1, frames - 1);
  const text = (x, y, fill, size, s) => `<text x="${x}" y="${y}" fill="${fill}" font-size="${size}">${escape(s)}</text>`;
  const line = (vals, lo, hi, top, h, ink, w, first = 0) => `<polyline fill="none" stroke="${ink}" stroke-width="${w}" points="${
    vals.map((v, i) => `${X(i + first).toFixed(1)},${(top + h - (v - lo) / (hi - lo || 1) * h).toFixed(1)}`).join(' ')}"/>`;
  const report = {};
  let out = '', y = 30;

  for (const k of names) {
    const f = faults(tracks[k]), v = steady(tracks[k]), all = v.flat();
    const lo = Math.min(...all), hi = Math.max(...all), fast = Math.max(...f.move, 1e-9), tall = ROW - 14;
    report[k] = { steps: f.steps, jumps: f.jumps, pulses: f.pulses, stalls: f.stalls };
    const clean = !(f.steps.length + f.jumps.length + f.pulses.length);
    out += `<rect x="${LEFT}" y="${y}" width="${wide}" height="${tall}" fill="#1b2233"/>`;
    out += text(12, y + 20, '#fff', 15, k) + text(12, y + 40, '#9fb0cc', 12, `${lo.toFixed(2)} to ${hi.toFixed(2)}`);
    out += text(12, y + 62, clean ? '#8fe39a' : BAD, 12, `${f.steps.length} steps, ${f.jumps.length} jumps${f.pulses.length ? `, pulse every ${f.pulses[0][2].toFixed(1)}` : ''}`);
    out += text(12, y + 110, '#9fb0cc', 12, `speed, top ${(fast / dt).toFixed(1)}/s`);
    for (const [a, b] of f.stalls) out += `<rect x="${X(a)}" y="${y}" width="${X(b) - X(a)}" height="${tall}" fill="#fff" opacity=".05"/>`;
    for (const [a, b] of f.pulses) out += `<rect x="${X(a)}" y="${y + 88}" width="${X(b) - X(a)}" height="${tall - 88}" fill="${BAD}" opacity=".3"/>`;
    for (const i of f.jumps) out += `<line x1="${X(i)}" x2="${X(i)}" y1="${y}" y2="${y + tall}" stroke="${BAD}"/>`;
    for (let c = 0; c < v[0].length; c++) out += line(v.map((p) => p[c]), lo, hi, y + 5, 80, INKS[c % INKS.length], 1.6);
    out += line(f.move, 0, fast, y + 92, 40, '#ffe27a', 1.2, 1);
    y += ROW;
  }
  for (const [label, i] of Object.entries(marks)) {
    out += `<line x1="${X(i)}" x2="${X(i)}" y1="24" y2="${y - 14}" stroke="#fff" stroke-dasharray="4 4" opacity=".6"/>` + text(X(i) + 4, 20, '#fff', 12, label);
  }
  return { report, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${y}" font-family="sans-serif"><rect width="100%" height="100%" fill="#10141f"/>${out}</svg>` };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [input, output] = process.argv.slice(2);
  if (!input) { console.error('usage: node motion-graph.mjs motion.json [graph.svg]'); process.exit(2); }
  const { svg, report } = graph(JSON.parse(readFileSync(input)));
  if (output) writeFileSync(output, svg);
  for (const [k, r] of Object.entries(report)) {
    const pulses = r.pulses.map(([a, b, gap]) => `${a}-${b} every ${gap.toFixed(1)}`).join(', ');
    console.log(k.padEnd(22), `steps ${r.steps.length}  jumps at ${r.jumps.join(' ') || 'none'}  pulses ${pulses || 'none'}`);
  }
}
