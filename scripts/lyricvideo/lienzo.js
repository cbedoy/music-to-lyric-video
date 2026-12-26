// Todo es función de t (segundos de la canción). Nada guarda estado entre cuadros.
const W = TALLA[0], H = TALLA[1], cv = document.getElementById(LIENZO), g = cv.getContext("2d");
const PI = Math.PI, sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
const lienzo = (w = W, h = H) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c.getContext("2d"); };
const mask = lienzo(), scan = lienzo(), tiny = lienzo(240, 135), tiny2 = lienzo(60, 34);
const lerp = (a, b, f) => a + (b - a) * f, clamp = (x, a = 0, b = 1) => max(a, min(b, x));
const ramp = (t, a, b) => { const f = clamp((t - a) / (b - a)); return f * f * (3 - 2 * f); };
const hump = (t, a, b, c, d) => ramp(t, a, b) * (1 - ramp(t, c, d));
const key = (t, pts) => { if (t <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (t < pts[i][0]) return lerp(pts[i-1][1], pts[i][1], ramp(t, pts[i-1][0], pts[i][0]));
  return pts[pts.length-1][1]; };
const rnd = n => { const x = sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const noise = x => { const i = Math.floor(x), f = x - i, u = f*f*(3-2*f); return lerp(rnd(i), rnd(i+1), u) * 2 - 1; };

// ---------- sonido ----------
const abre = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const MIX = abre(AUDIO.mix), VOZ = abre(AUDIO.voice), NB = AUDIO.bands;
const banda = (d, t, k) => { const f = max(0, t * AUDIO.fps), n = Math.floor(f), a = d[n*NB+k] || 0, b = d[(n+1)*NB+k] || 0; return lerp(a, b, f-n) / 255; };
const nivel = (d, t) => { let s = 0; for (let k = 0; k < NB; k++) s += banda(d, t, k); return s / NB; };
let B = new Array(NB).fill(0);                       // bandas del cuadro actual
const escucha = (t, voz = 0) => { B = B.map((_, k) => lerp(banda(MIX, t, k), banda(VOZ, t, k), voz)); };      // al empezar cada cuadro
const cuerda = (x, t, seed = 0) => { let y = 0; for (let k = 0; k < NB; k++) y += B[k] * sin(x * .0042 * (k + 1.3) + seed * 1.7 + k * 2.1) * cos(t * (5 + k * 2.3) + k + seed) / (1 + k * .16); return y; };

// ---------- color ----------
const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i+2), 16));
const mix = (a, b, f) => a.map((v, i) => lerp(v, b[i], f));
const css = (c, a = 1) => `rgba(${c.map(v => Math.round(v)).join(",")},${a})`;
const CREMA = hex("#fbf0dc"), OCRE = hex("#ffb63e"), CORAL = hex("#f2643a");
const paleta = (HORA, h) => { const i = min(HORA.length - 2, Math.floor(h)), f = h - i; return HORA[i].map((c, k) => mix(c, HORA[i+1][k], f)); };

// ---------- cuerpos ----------
// Unidades de estatura: pies en y=0, cabeza en y=-1. Pose: cadera, inclinación, manos, pies, mirada.
const rodilla = (a, b, l1, l2, lado) => { let dx = b[0]-a[0], dy = b[1]-a[1], d = Math.hypot(dx, dy) || 1e-6; const m = l1 + l2 - .002;
  if (d > m) { dx *= m/d; dy *= m/d; d = m; }
  const u = (l1*l1 - l2*l2 + d*d) / (2*d), v = Math.sqrt(max(0, l1*l1 - u*u)) * lado;
  return [[a[0] + dx/d*u - dy/d*v, a[1] + dy/d*u + dx/d*v], [a[0]+dx, a[1]+dy]]; };
const hueso = (c, a, b, r1, r2) => { const n = Math.atan2(b[1]-a[1], b[0]-a[0]); c.beginPath(); c.arc(a[0], a[1], r1, n + PI/2, n - PI/2); c.arc(b[0], b[1], r2, n - PI/2, n + PI/2); c.closePath(); c.fill(); };
function cuerpo(c, p, otro) {
  const d = p.d, s = [p.hip[0] + sin(p.lean) * .3, p.hip[1] - cos(p.lean) * .3], lado = d >= 0 ? 1 : -1;
  const nk = [s[0] + sin(p.lean + p.nod) * .07, s[1] - cos(p.lean + p.nod) * .07], hd = [s[0] + sin(p.lean + p.nod) * .125 + d*.008, s[1] - cos(p.lean + p.nod) * .125];
  for (const i of [0, 1]) {
    const o = i ? .022 : -.022, [kn, ft] = rodilla([p.hip[0] + o, p.hip[1]], [p.feet[i][0], p.feet[i][1] - .025], .235, .235, -lado);
    hueso(c, [p.hip[0] + o, p.hip[1]], kn, .05, .034); hueso(c, kn, ft, .034, .019); hueso(c, [ft[0] - d*.012, ft[1] + .008], [ft[0] + d*.058, ft[1] + .014], .017, .011);
    const so = [s[0] + (i ? .038 : -.038) * (.4 + .6*abs(d)), s[1] + .02], [el, ha] = rodilla(so, p.hands[i], .155, .15, lado);
    hueso(c, so, el, .031, .023); hueso(c, el, ha, .023, .014); hueso(c, ha, [ha[0] + (ha[0]-el[0])*.16, ha[1] + (ha[1]-el[1])*.16], .015, .01);
  }
  const px = cos(p.lean), py = sin(p.lean), at = (q, w) => [q[0] + px*w, q[1] + py*w];
  const sw = .066 + .016*(1-abs(d)), m = [lerp(s[0], p.hip[0], .6), lerp(s[1], p.hip[1], .6)];
  const pts = [at(s, -sw), at(m, -.047), at(p.hip, -.062), at(p.hip, .062), at(m, .047), at(s, sw)];
  c.beginPath(); c.moveTo(...at([s[0], s[1]-.028], 0)); c.quadraticCurveTo(...at([s[0], s[1]-.022], -sw), ...pts[0]); c.quadraticCurveTo(...pts[1], ...pts[2]);
  if (!otro) c.lineTo(p.hip[0] - .074, p.hip[1] + .06), c.lineTo(p.hip[0] + .066, p.hip[1] + .055);     // saco
  else c.quadraticCurveTo(p.hip[0], p.hip[1] + .07, ...pts[3]);
  c.lineTo(...pts[3]); c.quadraticCurveTo(...pts[4], ...pts[5]); c.quadraticCurveTo(...at([s[0], s[1]-.022], sw), ...at([s[0], s[1]-.028], 0)); c.fill();
  hueso(c, s, nk, .026, .022);
  c.save(); c.translate(...hd); c.rotate(p.lean + p.nod);
  c.beginPath(); c.ellipse(d*.004, 0, .044, .058, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(d*.03, -.012); c.lineTo(d*.056, .012); c.lineTo(d*.03, .024); c.fill();
  if (otro) { c.beginPath(); c.arc(-d*.045, -.036, .027, 0, 7); c.fill(); c.beginPath(); c.ellipse(-d*.012, -.022, .049, .046, 0, 0, 7); c.fill(); }
  else { c.beginPath(); c.ellipse(-d*.012, -.018, .05, .05, 0, 0, 7); c.fill(); }
  c.restore();
  return s;
}
const junta = (a, b, f) => { if (f <= 0) return a; if (f >= 1) return b; const v = (p, q) => Array.isArray(p) ? p.map((x, i) => v(x, q[i])) : lerp(p, q, f); const o = {}; for (const k in a) o[k] = v(a[k], b[k]); return o; };
const mueve = (p, x, y = 0) => ({ ...p, hip: [p.hip[0]+x, p.hip[1]+y], hands: p.hands.map(q => [q[0]+x, q[1]+y]), feet: p.feet.map(q => [q[0]+x, q[1]+y]) });
const parado = (t, d = 1, s = 0) => { const r = sin(t*1.5 + s) * .004; return { hip: [0, -.491 + r*.2], lean: .015*d + sin(t*.7+s)*.012, nod: -.06*d, d, hands: [[-.075 + r, -.43], [.08 + r, -.435]], feet: [[-.05, 0], [.055, 0]] }; };
const camina = (b, d = 1, s = 0) => { const pie = q => { q = ((q % 2) + 2) % 2; return q < 1 ? [d*lerp(.19, -.19, q), 0] : [d*lerp(-.19, .19, ramp(q, 1, 2)), -sin((q-1)*PI) * .06]; };
  const w = sin((b+.5+s)*PI); return { hip: [0, -.458 - abs(sin((b+s)*PI))*.03], lean: .06*d, nod: -.03*d, d, hands: [[-d*w*.15, -.45 - abs(w)*.03], [d*w*.15, -.45 - abs(w)*.03]], feet: [pie(b+s), pie(b+s+1)] }; };
const sentado = (t, d = 1, s = 0) => { const r = sin(t*1.3 + s) * .006; return { hip: [0, -.055], lean: .1*d + r, nod: -.12*d, d, hands: [[d*.2, -.2], [d*.25, -.2]], feet: [[d*.27, 0], [d*.33, 0]] }; };
// Dos que bailan. Regresa [quien vive, quien no está].
function baile(b) {
  const q = ((b % 32) + 32) % 32, abierto = max(hump(q, 7, 9, 10.5, 12), hump(q, 23, 25, 26.5, 28)), gira = hump(q, 11.5, 12.5, 15, 16), cae = hump(q, 28, 29.6, 30.6, 32);
  const giro = PI * (ramp(q, 1, 6.5) + ramp(q, 17, 22.5)) , c = cos(giro), sg = c >= 0 ? 1 : -1, hondo = sin(giro);
  const gap = lerp(.27, .8, abierto) + gira*.12 + cae*.1, sw = sin(b*PI/2) * .035 * (1 - cae);
  const ax = -gap/2*c + sw, bx = gap/2*c + sw, sube = i => max(0, sin((b + i) * PI)) * .035 * (1 - cae), hy = -.484 + abs(sin(b*PI)) * .012;
  const da = clamp(c*2.2, -1, 1), db = lerp(-da, -da * cos(q*PI*1.5), gira), mid = (ax+bx)/2;
  const union = [lerp(mid + hondo*.2, mid, abierto), lerp(-.78, -.66, abierto)];
  const alto = [bx, -1.07], man = [lerp(union[0], alto[0], gira), lerp(union[1], alto[1], gira)];
  const A = { hip: [ax, hy + cae*.05], lean: sg*(.03 + cae*.34) - abierto*sg*.1, nod: .08*da, d: da, feet: [[ax-.055 - cae*sg*.12, -sube(0)], [ax+.055 + cae*sg*.1, -sube(1)]],
    hands: [man, [lerp(lerp(bx - sg*.03, ax - sg*.3, max(abierto, gira)), bx - sg*.05, cae), lerp(-.66, -.72, abierto) + cae*.16]] };
  const B = { hip: [bx, hy + cae*.06], lean: -sg*.03 + abierto*sg*.12 + cae*sg*.75, nod: -.06*da + cae*sg*.3, d: db, feet: [[bx-.045, -sube(1)], [bx+.045 + cae*sg*.05, -sube(0)]],
    hands: [man, [lerp(lerp(ax + sg*.02, bx + sg*.3, max(abierto, gira)), bx + sg*.42, cae), lerp(-.77, -.8, abierto) + cae*.05]] };
  return [A, B];
}
const abrazoSolo = b => { const w = sin(b*PI/2) * .03, s = i => max(0, sin((b+i)*PI)) * .025; return { hip: [w, -.486], lean: .02 + w*.6, nod: .1, d: 1, hands: [[.2 + w, -.76], [.17 + w, -.63]], feet: [[-.055, -s(0)], [.055, -s(1)]] }; };

function traza(c, f, paso = 8, a = -20, z = W + 20) { c.beginPath(); for (let x = a; x <= z; x += paso) x === a ? c.moveTo(x, f(x)) : c.lineTo(x, f(x)); }
function flor(c, x, y, s, k, tono) { c.strokeStyle = tono; c.lineWidth = s * .16; c.beginPath(); c.moveTo(x, y + s * 2.6); c.quadraticCurveTo(x + s*.3, y + s, x, y); c.stroke();
  for (let r = 3; r > 0; r--) { c.fillStyle = css(mix(CORAL, OCRE, 1 - r/3 + .15)); for (let i = 0; i < 9; i++) { const a = i/9*2*PI + k + r; c.beginPath(); c.arc(x + cos(a)*s*.26*r, y + sin(a)*s*.2*r, s*.24, 0, 7); c.fill(); } } }

const GRANO = (() => { const c = lienzo(512, 512), im = c.createImageData(512, 512); let s = 7; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = s / 2147483647; im.data[i] = im.data[i+1] = im.data[i+2] = v > .5 ? 255 : 0; im.data[i+3] = abs(v - .5) * 46; } c.putImageData(im, 0, 0); return c.canvas; })();
const TRAMA = (() => { const c = lienzo(14, 14); c.fillStyle = "#fff"; c.beginPath(); c.arc(3.5, 3.5, 2.1, 0, 7); c.arc(10.5, 10.5, 2.1, 0, 7); c.fill(); return c.canvas; })();

function lineasDeLuz(e, sep = 7.5) {                                                                                 // el relleno de quienes ya no están
  scan.clearRect(0, 0, W, H); const gr = scan.createLinearGradient(0, 150, 0, 900); gr.addColorStop(0, css(CREMA)); gr.addColorStop(.6, css(OCRE)); gr.addColorStop(1, css(CORAL));
  scan.strokeStyle = gr; scan.lineWidth = sep * .62;
  for (let y = 0; y < H; y += sep) { traza(scan, x => y + cuerda(x * 2.2, e.t, y * .013) * 4.2, 9); scan.stroke(); }
}
function deLuz(e, pinta, alfa) {                                                                          // pinta(c) dibuja la silueta; aquí se vuelve luz
  mask.setTransform(1, 0, 0, 1, 0, 0); mask.globalCompositeOperation = "source-over"; mask.clearRect(0, 0, W, H); mask.fillStyle = "#ffca70"; pinta(mask); mask.setTransform(1, 0, 0, 1, 0, 0);
  tiny.clearRect(0, 0, 240, 135); tiny.drawImage(mask.canvas, 0, 0, 240, 135); tiny2.clearRect(0, 0, 60, 34); tiny2.drawImage(tiny.canvas, 0, 0, 60, 34);
  g.save(); g.globalCompositeOperation = "lighter"; g.imageSmoothingQuality = "high"; g.globalAlpha = alfa * (.42 + .3 * nivel(MIX, e.t)); g.drawImage(tiny2.canvas, 0, 0, W, H); g.globalAlpha = alfa * .18; g.drawImage(tiny.canvas, 0, 0, W, H); g.restore();
  mask.globalCompositeOperation = "source-in"; mask.drawImage(scan.canvas, 0, 0); g.globalAlpha = alfa; g.drawImage(mask.canvas, 0, 0); g.globalAlpha = 1;
}

function estela(e, p, x, y, h, s, alfa) { const ox = x + p.hip[0]*h + sin(p.lean)*.27*h, oy = y + (p.hip[1] - cos(p.lean)*.28)*h*s, dir = p.d > 0 ? -1 : 1; g.save(); g.globalAlpha = alfa; g.lineCap = "round";
  for (let k = 0; k < 5; k++) { g.beginPath(); for (let u = 0; u <= 1; u += .03) { const px = ox + dir * u * (300 + k * 60) , py = oy + u * (k - 2) * 26 - sin(u * PI) * 60 + sin(u * 7 - e.t * 2.4 + k * .35) * 34 * u + cuerda(u * 900, e.t, k) * 9 * u; u ? g.lineTo(px, py) : g.moveTo(px, py); } g.strokeStyle = css(mix(CREMA, k % 2 ? OCRE : CORAL, k * .18), .85 - k * .1); g.lineWidth = 4.5 - k * .5; g.stroke(); } g.restore(); }
function pareja(t, h, h2, sienta, d, k) {                                  // manos juntas aunque midan distinto
  if (sienta) { const a = sentado(t, d, k), b = sentado(t, d, k + 1); return [a, { ...b, nod: d * .26, lean: d * .2 }, -d * .4 * h]; }
  const sep = .36 * (h + h2) / 2 * d, m = sep / 2, y = -.5 * min(h, h2), a = parado(t, d, k), b = parado(t, -d, k + 2); a.nod = -d * (h2 > h * 1.3 ? .4 : .12); b.nod = d * (h2 > h * 1.3 ? .34 : .1);
  a.hands = [[-d * .08, -.43], [m / h, y / h]]; b.hands = [[(m - sep) / h2, y / h2], [d * .08, -.43]]; return [a, b, sep]; }
const grano = t => { g.save(); g.globalAlpha = .55; const q = Math.floor(t * 10); g.translate(-Math.floor(rnd(q) * 500), -Math.floor(rnd(q + .5) * 500)); for (let x = 0; x < W + 512; x += 512) for (let y = 0; y < H + 512; y += 512) g.drawImage(GRANO, x, y); g.restore(); };
