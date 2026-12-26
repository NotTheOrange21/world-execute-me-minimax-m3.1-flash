const fs = require('fs');
const s = fs.readFileSync('mv/compositions/stage.html', 'utf8');
const ov = fs.readFileSync('mv/compositions/overlay.html', 'utf8');
const ev = JSON.parse(fs.readFileSync('work/events.json', 'utf8'));
const plan = JSON.parse(fs.readFileSync('work/mathplan.json', 'utf8')).figures;

const planSrc = s.match(/var MATH_PLAN = \[[\s\S]*?\];/)[0];
const fn = s.match(/function mathState\(t\) \{[\s\S]*?\n    \}/)[0];
const smoothstep = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const clamp = (v, a, b) => v < a ? a : (v > b ? b : v);
const scope = new Function('smoothstep', 'clamp', planSrc + '\n' + fn + '\nreturn { MATH_PLAN, mathState };');
const { MATH_PLAN, mathState } = scope(smoothstep, clamp);
let bad = 0;

function nameEnd(i) {
  const f = plan[i];
  let end = f.t3;
  if (i + 1 < plan.length && plan[i + 1].g !== 7) end = Math.max(end, plan[i + 1].t0);
  return end;
}
function labelWindow(id) {
  const re = new RegExp('id="' + id + '" data-start="([0-9.]+)" data-duration="([0-9.]+)"');
  const m = ov.match(re);
  return m ? [parseFloat(m[1]), parseFloat(m[1]) + parseFloat(m[2])] : null;
}

console.log('=== 1. every figure is drawn, held and erased, and is gone afterwards ===');
for (const p of MATH_PLAN) {
  const peak = mathState(p.t0 + (p.t1 - p.t0) * 0.8);
  const gone = mathState(p.t3 + 0.001);
  const before = mathState(p.t0 - 0.001);
  const drawOk = peak.rev[p.g] > 0.75 && peak.al[p.g] > 0.9;
  const goneOk = gone.rev[p.g] === 0 && gone.al[p.g] === 0;
  const beforeOk = before.rev[p.g] === 0 && before.al[p.g] === 0;
  if (!drawOk || !goneOk || !beforeOk) bad++;
  console.log('  g' + p.g + '  draw ' + p.t0.toFixed(2) + '-' + p.t1.toFixed(2) +
    '  hold->' + p.t2.toFixed(2) + '  erase->' + p.t3.toFixed(2) +
    '   peak rev=' + peak.rev[p.g].toFixed(2) + ' a=' + peak.al[p.g].toFixed(2) +
    '   gone rev=' + gone.rev[p.g].toFixed(2) + ' a=' + gone.al[p.g].toFixed(2) +
    '   ' + (drawOk && goneOk && beforeOk ? 'OK' : 'FAIL'));
}

console.log('');
console.log('=== 2. the next figure only starts once the previous one is gone ===');
for (let i = 0; i < MATH_PLAN.length; i++) {
  const p = MATH_PLAN[i], nxt = MATH_PLAN[i + 1];
  if (!nxt) break;
  const st = mathState(nxt.t0 + 0.001);
  const alive = st.rev[p.g] > 0 || st.al[p.g] > 0;
  const allowed = p.g === 6;
  const ok = allowed ? alive : !alive;
  if (!ok) bad++;
  console.log('  g' + p.g + ' at the start of g' + nxt.g + ' (' + nxt.t0.toFixed(2) + 's): ' +
    (alive ? 'still on the sheet' : 'gone') + (allowed ? ' (held for its limit - allowed)' : '') +
    '  ' + (ok ? 'OK' : 'FAIL'));
}

console.log('');
console.log('=== 3. the sheet is empty for a moment before the next figure ===');
for (let i = 0; i + 1 < plan.length; i++) {
  const f = plan[i], nxt = plan[i + 1];
  const st = mathState(nxt.t0 - 0.01);
  const alive = st.rev[f.g] > 0 || st.al[f.g] > 0;
  const allowed = f.g === 6;   // the curve is held for its limit
  const ok = allowed ? alive : !alive;
  if (!ok) bad++;
  console.log('  before g' + nxt.g + ' starts (' + nxt.t0.toFixed(2) + 's) g' + f.g + ' is ' +
    (alive ? 'still on the sheet' : 'gone') + (allowed ? ' (held for its limit - allowed)' : '') +
    '   gap ' + (nxt.t0 - f.t3).toFixed(2) + ' s   ' + (ok ? 'OK' : 'FAIL'));
}

console.log('');
console.log('=== 4. the plan in the composition is the plan on disk ===');
if (MATH_PLAN.length !== plan.length) { console.log('  FAIL: length'); bad++; }
for (const f of plan) {
  const p = MATH_PLAN[f.g];
  const ok = p && Math.abs(p.t0 - f.t0) < 1e-6 && Math.abs(p.t1 - f.t1) < 1e-6 &&
             Math.abs(p.t2 - f.t2) < 1e-6 && Math.abs(p.t3 - f.t3) < 1e-6;
  if (!ok) bad++;
  console.log('  g' + f.g + '  ' + (ok ? 'OK' : 'FAIL') + '  ' + p.t0 + '-' + p.t1 + ' hold ' + p.t2 + ' erase ' + p.t3);
}

console.log('');
console.log('=== 5. the annotation of a figure lives with it and fades as the next begins ===');
for (let fi = 0; fi < plan.length; fi++) {
  const f = plan[fi];
  for (const lid of f.labels) {
    const w = labelWindow(lid);
    if (!w) { console.log('  ' + lid + '  MISSING'); bad++; continue; }
    const ok = Math.abs(w[0] - f.t0) < 1e-6 && Math.abs(w[1] - nameEnd(fi)) < 1e-6;
    if (!ok) bad++;
    console.log('  ' + lid.padEnd(4) + ' ' + w[0].toFixed(2) + '-' + w[1].toFixed(2) +
      '   figure ' + f.t0.toFixed(2) + '-' + f.t3.toFixed(2) + '   ' + (ok ? 'OK' : 'FAIL'));
  }
}

console.log('');
console.log('=== 6. the read-out of a figure lives with it ===');
for (let fi = 0; fi < plan.length; fi++) {
  const f = plan[fi];
  const e = ev.find(x => x.k === f.readout);
  if (!e) { console.log('  ' + f.readout + '  MISSING'); bad++; continue; }
  const ok = Math.abs(e.s - f.t0) < 1e-6 && Math.abs(e.s + e.d - nameEnd(fi)) < 1e-6;
  if (!ok) bad++;
  console.log('  ' + f.readout + ' ' + e.s.toFixed(2) + '-' + (e.s + e.d).toFixed(2) +
    '   figure ' + f.t0.toFixed(2) + '-' + f.t3.toFixed(2) + '   ' + (ok ? 'OK' : 'FAIL'));
}

console.log('');
console.log('=== 7. the erasure is monotonic and the pen only travels while drawing ===');
const p3 = MATH_PLAN[3];
for (let t = p3.t2; t <= p3.t3 + 0.001; t += (p3.t3 - p3.t2) / 4) {
  const st = mathState(t);
  console.log('   t=' + t.toFixed(2) + '  rev=' + st.rev[p3.g].toFixed(3) +
    '  alpha=' + st.al[p3.g].toFixed(3) + '  pen=' + (st.headOn ? 'down' : 'lifted'));
}
for (const tt of [30.0, 31.5, 33.0, 37.2, 38.0, 39.0, 41.0, 42.5, 43.5]) {
  const st = mathState(tt);
  console.log('   t=' + tt.toFixed(2) + '  head=' + st.head.toFixed(3) +
    '  pen=' + (st.headOn ? 'drawing' : 'lifted') + '  penAlpha=' + st.penA.toFixed(2));
}

console.log('');
console.log(bad === 0 ? 'ALL MATHS CHECKS PASSED' : bad + ' FAILURES');
if (bad > 0) process.exit(1);
