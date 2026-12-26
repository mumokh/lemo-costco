// Subtitle check (English-only film, adapted from the demo's bilingual checker).
//   node tools/subcheck.mjs [path/to/costco.srt]
// 1. In the page (window.SUBCHECK): the English line of every cue is measured with the
//    burned-in fonts (white-space: nowrap; nothing ever wraps) and must be narrower than the safe width.
// 2. In the .srt: every cue is one English line, no hard wrap. (The demo expects two lines,
//    Chinese then English; this film is English-only, so one line.)
// 3. Timing: every cue must cover its spoken part (from scenes/film.json). The demo's
//    +0.6 s pad assumes sparse cues; this film's 187 cues are 0.25 s apart, so the hold is
//    speech + 0.15 s and the rule is simply "cover the speech."
import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), DEMO = path.resolve(HERE, '..');
const LIB = process.env.LIB || path.resolve(DEMO, '../../..');
const { openDemo, closeServer } = await import(path.join(LIB, 'core/render/page.mjs'));
const { browser, page } = await openDemo(DEMO, { w: 1920, h: 1080 });
const rows = await page.evaluate(() => window.SUBCHECK());
await browser.close(); closeServer();
let bad = 0;
for (const r of rows) {
  const ok = r.ok; if (!ok) bad++;
  console.log(`${ok ? 'OK ' : 'BAD'} #${String(r.i + 1).padStart(3)}  en ${String(r.we).padStart(4)} px  (safe ${r.safe})  ${r.en}`);
}
const scene = JSON.parse(fs.readFileSync(path.join(DEMO, 'scenes/film.json'), 'utf8'));
for (const [i, s] of (scene.subs || []).entries()) {
  const d = s.t1 - s.t0;
  if (d + 1e-6 < (s.speech || 0)) { bad++; console.log(`BAD #${i + 1} on screen ${d.toFixed(2)} s, shorter than its speech (${s.speech?.toFixed(2)} s)`); }
}
const srt = process.argv[2] || path.join(DEMO, 'out/costco.srt');
if (fs.existsSync(srt)) {
  const blocks = fs.readFileSync(srt, 'utf8').trim().split(/\r?\n\r?\n/);
  for (const b of blocks) {
    const L = b.split(/\r?\n/), text = L.slice(2);
    if (text.length !== 1 || /\n/.test(text[0])) { bad++; console.log(`BAD srt cue ${L[0]}: expected exactly one English line, no wrap, got ${JSON.stringify(text)}`); }
  }
  console.log(`srt: ${blocks.length} cues checked (${srt})`);
} else console.log(`srt not found yet: ${srt}`);
console.log(bad ? `subcheck: ${bad} problems` : `subcheck: OK (${rows.length} cues, each on one line inside the safe width)`);
process.exit(bad ? 1 : 0);
