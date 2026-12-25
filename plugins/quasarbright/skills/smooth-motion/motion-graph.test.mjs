// node --test motion-graph.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { faults, graph } from './motion-graph.mjs';

const frames = (n, f) => Array.from({ length: n }, (_, i) => f(i));
const ease = (x) => { const k = Math.max(0, Math.min(1, x)); return k * k * (3 - 2 * k); };
const counts = (v) => { const f = faults(v); return [f.steps.length, f.jumps.length, f.pulses.length]; };

test('an eased move is clean', () => assert.deepEqual(counts(frames(120, (i) => ease(i / 119) * 5)), [0, 0, 0]));
test('a slow wave is clean', () => assert.deepEqual(counts(frames(240, (i) => [Math.sin(i / 25), Math.cos(i / 25)])), [0, 0, 0]));
test('a held pose is clean', () => assert.deepEqual(counts(frames(60, () => [1, 2, 3])), [0, 0, 0]));
test('a 50 Hz pose drawn five times slower shows steps', () =>
  assert.ok(faults(frames(180, (i) => ease(Math.floor(i / 6) * 6 / 179) * 5)).steps.length > 20));
test('the same slow clock under easing shows a pulse with its beat', () => {
  let shown = 0;
  const pulse = faults(frames(180, (i) => (shown += (Math.floor(i / 6) * 0.2 - shown) * 0.3))).pulses[0];
  assert.ok(Math.abs(pulse[2] - 6) < 0.5);
});
test('a pose that snaps is a jump on that frame', () =>
  assert.deepEqual(faults(frames(120, (i) => i * 0.02 + (i >= 60 ? 0.5 : 0))).jumps, [60]));
test('a quaternion that flips sign has not moved', () =>
  assert.deepEqual(counts(frames(120, (i) => { const a = i / 60, s = i % 40 < 20 ? 1 : -1; return [0, s * Math.sin(a), 0, s * Math.cos(a)]; })), [0, 0, 0]));
test('labels are escaped', () => assert.ok(!graph({ tracks: { '<b>': [0, 1, 2] } }).svg.includes('<b>')));
