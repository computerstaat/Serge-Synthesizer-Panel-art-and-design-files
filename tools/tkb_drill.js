// Touch keyboard panel: main board standoffs in the artwork, and the 1:1 drill template made from the artwork.
//   node tools/tkb_drill.js      (needs Playwright with Chromium)
// Rewrites Modern/Vector Graphics/Full Panel/Touch_Activated_Keyboard_Sequencer[_Black].svg (Standoffs layer and drill marks only)
// and Modern/Drill Templates/Full Panel/Touch_Activated_Keyboard_Sequencer.pdf (every hole, read back from the XXX layer).
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', 'Modern'), NAME = 'Touch_Activated_Keyboard_Sequencer';
const W = 431.8, H = 177.8, U = 96 / 25.4;                       // panel in mm, artwork units per mm
// TKB_Core_Own_rev1.0 has its holes on a 144.4 mm square (SergeModules). It sits centred top to bottom, as The Human Comparator's
// does, and about 2.9 mm further left than theirs, so the top right standoff clears the body of the UP/DOWN toggle.
const PITCH = 144.4, X0 = 242.35, Y0 = (H - PITCH) / 2;
const STAND = [[X0, Y0, 0], [X0 + PITCH, Y0, 0], [X0, Y0 + PITCH, 1], [X0 + PITCH, Y0 + PITCH, 1]];   // 1 = countersunk, under the key pad
const file = s => path.join(ROOT, 'Vector Graphics', 'Full Panel', NAME + s + '.svg'), n = v => v.toFixed(4);

function addStandoffs(s) {
  s = s.replace(/ *<g id="layer-Standoffs"[\s\S]*?<!-- end standoffs --><\/g>\n?/, '').replace(/ *<path id="xxx-standoff-\d"[^>]*\/>\n?/g, '');
  const a = 1.37 * U, marks = STAND.map(([x, y], i) => `  <path id="xxx-standoff-${i + 1}" d="M ${n(x * U - a)},${n(y * U - a)} l ${n(2 * a)},${n(2 * a)} m 0,${n(-2 * a)} l ${n(-2 * a)},${n(2 * a)}" style="fill:none;stroke:#1d1d1b;stroke-width:2.4"/>\n`).join('');
  const heads = STAND.map(([x, y, c], i) => `<g id="standoff-${i + 1}"><circle cx="${n(x * U)}" cy="${n(y * U)}" r="${n(2.75 * U)}" style="fill:#d3d1d3;stroke:#000000;stroke-width:1"/><circle cx="${n(x * U)}" cy="${n(y * U)}" r="${n(1.25 * U)}" style="fill:#1d1d1b;stroke:none"/></g>`).join('');
  const x = s.indexOf('<g id="layer-XXX"'), at = s.indexOf('>', x) + 1;
  s = s.slice(0, at) + '\n' + marks + s.slice(at).replace(/^\n/, '');
  const k = s.indexOf('<g id="layer-Key-Pads"');
  if (x < 0 || k < 0) throw Error('layers not found');
  return s.slice(0, k) + `<g id="layer-Standoffs" inkscape:groupmode="layer" inkscape:label="Main board standoffs (M3 screws)">${heads}<!-- end standoffs --></g>\n` + s.slice(k);
}

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  for (const v of ['', '_Black']) fs.writeFileSync(file(v), addStandoffs(fs.readFileSync(file(v), 'utf8')));
  const art = fs.readFileSync(file(''), 'utf8').replace(/<\?xml[^>]*>/, '');
  await p.setContent('<body style="margin:0">' + art);
  // every drill mark, and what sits on it
  const holes = await p.evaluate(W => {
    const R = document.querySelector('svg').getBoundingClientRect(), k = W / R.width;
    const box = e => { const q = e.getBoundingClientRect(); return {x: ((q.left + q.right) / 2 - R.left) * k, y: ((q.top + q.bottom) / 2 - R.top) * k, w: q.width * k}; };
    const L = id => document.getElementById(id), near = (l, m) => l.find(o => Math.hypot(o.x - m.x, o.y - m.y) < .3);
    const parts = [...L('layer-Jacks-Knobs').children, L('layer-Mod-TKB2'), L('layer-Mod-UD')].map(box);
    const open = [...L('layer-THC-Touch-Openings').children].map(e => ({...box(e), slot: e.tagName === 'rect'}));
    return [...L('layer-XXX').children].map(e => {
      const m = box(e), o = near(open, m), q = near(parts, m);
      m.kind = o ? (o.slot ? 'slot' : 'round7') : !q ? (e.id.startsWith('xxx-standoff') ? 'stand' : 'rack') : q.w > 11.5 ? 'round7' : q.w > 10 ? 'jack' : 'toggle';
      return m;
    });
  }, W);
  const count = {}; holes.forEach(h => count[h.kind] = (count[h.kind] || 0) + 1);
  const cross = (h, r) => `<path d="M${h.x - r - 1.5} ${h.y}h${2 * r + 3}M${h.x} ${h.y - r - 1.5}v${2 * r + 3}"/>`;
  const label = (h, r, t) => `<text x="${h.x + r + .5}" y="${h.y - r - .3}">${t}</text>`;
  const draw = h => {
    if (h.kind === 'slot') return `<rect x="${h.x - 3.5}" y="${h.y - 1.5}" width="7" height="3" rx="1.5"/>` + cross(h, 1.5) + label(h, 3, '7 x 3');
    if (h.kind === 'jack') { const r = 4.165, a = 3.175, d = Math.sqrt(r * r - a * a); return `<path d="M${h.x - a} ${h.y - d}A${r} ${r} 0 0 1 ${h.x + a} ${h.y - d}V${h.y + d}A${r} ${r} 0 0 1 ${h.x - a} ${h.y + d}Z"/>` + cross(h, r) + label(h, r - .4, '8.33 D'); }
    const d = {rack: 3.2, stand: 3.2, toggle: 6.35, round7: 7}[h.kind], c = `<circle cx="${h.x}" cy="${h.y}" r="${d / 2}"/>` + cross(h, d / 2);
    if (h.kind !== 'stand') return c + label(h, d / 2, d);
    const csk = h.y > H / 2; return `<g class="st">${c}${csk ? `<circle cx="${h.x}" cy="${h.y}" r="3.1" stroke-dasharray=".6 .5"/>` : ''}${csk ? `<text x="${h.x - 4}" y="${h.y + 5.6}">3.2 csk standoff</text>` : `<text x="${h.x - 4}" y="${h.y - 4.4}">3.2 standoff</text>`}</g>`;
  };
  const faint = art.replace(/<svg /, `<svg x="0" y="0" `).replace('height="7in" width="17in"', `height="${H}" width="${W}"`);
  const PW = W + 24, PH = H + 34;
  await p.setContent(`<style>@page{size:${PW}mm ${PH}mm;margin:0}body{margin:0}</style><svg xmlns="http://www.w3.org/2000/svg" style="display:block;width:${PW}mm;height:${PH - .1}mm" viewBox="0 0 ${PW} ${PH - .1}">
<style>.d *{fill:none;stroke:#000;stroke-width:.2}.d text{fill:#000;stroke:none;font:1.6px sans-serif}.d .st *{stroke:#c00000}.d .st text{fill:#c00000;stroke:none}</style>
<text x="12" y="7" style="font:bold 3.6px sans-serif">Touch Activated Keyboard Sequencer - drill template</text>
<text x="12" y="11.5" style="font:2.5px sans-serif">Print at 100 % (no scaling). Hole sizes in mm. Panel 431.80 x 177.80 mm, seen from the front. Red: M3 standoffs for the main board, ${PITCH} mm apart both ways; the lower two are countersunk (csk), the key pad covers them.</text>
<g transform="translate(12 16)"><g opacity=".16">${faint}</g><g class="d"><rect width="${W}" height="${H}"/>${holes.map(draw).join('')}</g>
<path d="M0 6V9M0 7.5H50M50 6V9" transform="translate(0 ${H})" stroke="#000" stroke-width=".25" fill="none"/><text x="53" y="${H + 8.4}" style="font:2.5px sans-serif">50 mm - measure this to check the scale</text></g></svg>`);
  await p.pdf({path: path.join(ROOT, 'Drill Templates', 'Full Panel', NAME + '.pdf'), width: PW + 'mm', height: PH + 'mm', printBackground: true, preferCSSPageSize: true});
  await b.close(); console.log(holes.length, 'holes', count);
})();
