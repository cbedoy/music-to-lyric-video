// Tipografía pura: las palabras son el dibujo. Escenas (una por frase): llora, estalla, llena, filas, ciudad, atraviesa, late.
const TINTA = { fondo: "#0d0d0f", letra: "#f3efe6", golpe: "#ff3d1f", ...(typeof COLORES === "undefined" ? {} : COLORES) };
const ALTA = "400 300px 'League Gothic'", GRUESA = "400 300px 'Archivo Black'", hoja = lienzo(), MAY = w => limpia(w[0]).toUpperCase();
const entra = (t, w, d = .16) => { const f = clamp((t - w[1] + .03) / d); return 1 - (1 - f) ** 3; };
// La palabra estirada hasta llenar la caja exacta.
function ajusta(c, s, x, y, w, h, fuente = ALTA) { c.font = fuente; c.textBaseline = "alphabetic"; c.textAlign = "left"; const m = c.measureText(s), an = m.actualBoundingBoxLeft + m.actualBoundingBoxRight || 1, al = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent || 1;
  c.save(); c.translate(x, y); c.scale(w / an, h / al); c.fillText(s, m.actualBoundingBoxLeft, m.actualBoundingBoxAscent); c.restore(); }
// Reparte la frase en un muro de palabras que llena la caja; llama pon(palabra, x, y, w, h, i).
function muro(f, [x, y, w, h], pon, n) { const filas = renglones(f.w.map(q => [MAY(q), ...q.slice(1)]), n ?? (ALTO ? clamp(Math.ceil(f.w.reduce((s, q) => s + MAY(q).length + 1, 0) / 9), 1, 5) : undefined)), pesos = filas.map(r => r.some(q => q[3]) ? 1.5 : 1), total = pesos.reduce((a, b) => a + b), aire = 26; let yy = y, i = 0;
  filas.forEach((r, k) => { const hueco = W * .05, hh = (h - aire * (filas.length - 1)) * pesos[k] / total, largo = r.map(q => max(1.6, q[0].length)), s = largo.reduce((a, b) => a + b); let xx = x; const util = w - hueco * (r.length - 1);
    r.forEach((q, j) => { const ww = util * largo[j] / s; pon(q, xx, yy, ww, hh, i++); xx += ww + hueco; }); yy += hh + aire; }); }
// En vertical deja libre lo que tapan los botones de Shorts, Reels y TikTok.
const CAJA = ALTO ? [W * .06, H * .09, W * .88, H * .66] : [W * .045, H * .07, W * .91, H * .80], tono = q => q[3] ? TINTA.golpe : TINTA.letra;
const pinta = (c, t, f, caja = CAJA, n) => muro(f, caja, (q, x, y, w, h) => { const e = entra(t, q); if (t < q[1] - .03) return; c.fillStyle = tono(q); ajusta(c, q[0], x, y + h * (1 - e) , w, h * e); }, n);
const pulso = t => .5 * nivel(MIX, t) + .5 * banda(MIX, t, 1);

const ESTILO = {
  llora(t, f) {                                              // la frase escurre hacia abajo, columna por columna
    hoja.clearRect(0, 0, W, H); const caja = [CAJA[0], H * .07, CAJA[2], H * .56]; pinta(hoja, t, f, caja);
    const k = clamp((t - f.w[0][1]) / max(1, f.z - f.w[0][1])), base = caja[1] + caja[3], paso = 6; g.drawImage(hoja.canvas, 0, 0, W, base, 0, 0, W, base);
    for (let x = 0; x < W; x += paso) { const q = Math.floor(x / paso), l = (max(0, noise(q * .23)) ** 1.5 * 1.3 + max(0, noise(q * .9 + 40)) * .25) * k * H * .5 * (1 + .25 * pulso(t)); if (l > 4) g.drawImage(hoja.canvas, x, base - 7, paso, 5, x, base - 5, paso + .5, l + 5); } },
  estalla(t, f) {                                            // la palabra clave revienta en astillas desde el centro
    const q = f.w.find(w => w[3]), d = t - q[1] - .34, otras = { ...f, w: f.w.filter(w => w !== q) }, s = MAY(q), caja = [W * .07, H * .12, W * .86, otras.w.length ? H * .48 : H * .72];
    hoja.clearRect(0, 0, W, H); if (t > q[1] - .03) { hoja.fillStyle = TINTA.golpe; ajusta(hoja, s, ...caja); }
    const v = d < 0 ? 0 : 1 - Math.exp(-d * 2.1), nx = 16, ny = 7, cx = W / 2, cy = caja[1] + caja[3] / 2, ax = W / nx, ay = (caja[3] + 60) / ny;
    if (d < 0) { const z = 1 + .12 * clamp((d + .34) / .34); g.save(); g.translate(cx, cy); g.scale(z, z); g.translate(-cx, -cy); g.drawImage(hoja.canvas, 0, 0); g.restore(); }
    else for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) for (const m of [0, 1]) { const n = i * 31 + j * 7 + m, x = i * ax, y = caja[1] - 30 + j * ay, px = x + ax * (m ? .66 : .33), py = y + ay * (m ? .66 : .33), a = Math.atan2(py - cy, px - cx), r = v * (170 + 620 * rnd(n)) * (.35 + Math.hypot(px - cx, (py - cy) * 2) / W);
      g.save(); g.translate(px + cos(a) * r, py + sin(a) * r * .9 + v * v * 90); g.rotate((rnd(n + 9) - .5) * 5 * v); g.beginPath(); m ? (g.moveTo(ax * .36, -ay * .68), g.lineTo(ax * .36, ay * .36), g.lineTo(-ax * .68, ay * .36)) : (g.moveTo(-ax * .35, -ay * .35), g.lineTo(ax * .69, -ay * .35), g.lineTo(-ax * .35, ay * .69)); g.closePath(); g.clip(); g.drawImage(hoja.canvas, -px, -py); g.restore(); }
    if (otras.w.length) pinta(g, t, otras, [CAJA[0], H * (ALTO ? .62 : .66), CAJA[2], H * (ALTO ? .15 : .21)], ALTO ? 2 : 1);
    if (d > 0 && d < .09) { g.globalCompositeOperation = "difference"; g.fillStyle = "#fff"; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over"; } },
  llena(t, f) {                                              // la frase se repite y sube hasta tapar el cuadro
    const k = clamp((t - f.w[0][1]) / max(.6, f.w.at(-1)[2] - f.w[0][1])), n = 9, h = H / n, van = k * n; for (let r = 0; r < n; r++) { const e = clamp(van - r + .6); if (!e) continue; const y = H - (r + 1) * h, vivo = r === n - 5; g.fillStyle = r % 2 ? TINTA.letra : TINTA.golpe; g.fillRect(0, y + h * (1 - e), W, h * e + 1); }
    const fr = f.w.filter(w => t >= w[1] - .03).map(MAY).join(" "); if (fr) for (let r = 0; r < n; r++) { if (van - r < .4) continue; const y = H - (r + 1) * h; g.fillStyle = TINTA.fondo; g.save(); g.beginPath(); g.rect(0, y, W, h); g.clip(); ajusta(g, fr, W * .015, y + h * .12, W * .97, h * .76); g.restore(); }
    if (van < 1.4) pinta(g, t, f, [CAJA[0], H * .1, CAJA[2], H * .6]); },
  filas(t, f) {                                              // cinta de la frase en contorno; la palabra que se canta, sólida y enorme
    const s = f.w.map(MAY).join(" ") + "   ", h = H / 6; g.font = "400 " + h * .98 + "px 'League Gothic'"; g.textBaseline = "alphabetic"; g.textAlign = "left"; const an = g.measureText(s).width; g.lineWidth = 2;
    for (let r = 0; r < 6; r++) { g.strokeStyle = r % 2 ? TINTA.golpe : TINTA.letra; g.globalAlpha = .34; const v = (r % 2 ? 1 : -1) * (t * 130 + r * 211); for (let x = ((v % an) + an) % an - an; x < W; x += an) g.strokeText(s, x, h * (r + .86)); } g.globalAlpha = 1;
    const van = f.w.filter(w => t >= w[1] - .03); if (!van.length) return; const q = van.at(-1), e = entra(t, q), p = MAY(q), w = min(W * .92, 250 * p.length + 200), hh = H * .5, x = (W - w) / 2, y = H * .24; g.fillStyle = q[3] ? TINTA.golpe : TINTA.letra; g.fillRect(x - 34, y - 34 + (hh + 68) * (1 - e) / 2, w + 68, (hh + 68) * e); g.fillStyle = TINTA.fondo; if (e > .3) ajusta(g, p, x, y + hh * (1 - e) / 2, w, hh * e); },
  ciudad(t, f) {                                             // edificios hechos de palabras, con ventanas que se prenden
    const todas = f.w.map(MAY).filter(s => s.length > 2), n = ALTO ? 9 : 15, w = W / n, k = clamp((t - f.a) / 1.4); for (let i = 0; i < n; i++) { const s = todas[i % todas.length] || MAY(f.w[0]), alto = H * (.26 + .5 * rnd(i * 3.3)) * ramp(k, i % 5 * .08, .6 + i % 5 * .08); if (alto < 9) continue;
      const vivo = i % 4 === 1; g.fillStyle = vivo ? TINTA.golpe : css(hex(TINTA.letra), .16 + .2 * rnd(i)); g.save(); g.translate(i * w + 4, H); g.rotate(-PI / 2); ajusta(g, s, 0, 0, alto, w - 8); g.restore();
      for (let j = 0; j < 14; j++) if (rnd(i * 17 + j + Math.floor(t * 1.5 + rnd(j + i)) * 5) > .8) { g.fillStyle = TINTA.letra; g.fillRect(i * w + 10 + rnd(j + i * 9) * (w - 34), H - alto * rnd(j * 3 + i), 11, 17); } }
    const caja = [CAJA[0], H * .06, CAJA[2], H * .47]; muro(f, caja, (q, x, y, ww, h) => { const e = entra(t, q); if (t < q[1] - .03) return; g.fillStyle = TINTA.fondo; g.fillRect(x - 12, y - 12, ww + 24, h * e + 24); g.fillStyle = tono(q); ajusta(g, q[0], x, y, ww, h * e); }); },
  atraviesa(t, f) {                                          // un rayo parte la frase y las mitades se corren
    hoja.clearRect(0, 0, W, H); pinta(hoja, t, f, [W * .09, H * .1, W * .82, H * .72]); const q = f.w.find(w => w[3]), d = t - q[1], v = d < 0 ? 0 : (1 - Math.exp(-d * 14)) * (30 + 50 * Math.exp(-d * 3)), pts = [[-60, H * .80], [W * .27, H * .52], [W * .36, H * .63], [W * .66, H * .28], [W * .72, H * .40], [W + 60, H * .06]];
    for (const m of [-1, 1]) { g.save(); g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.lineTo(W + 60, m < 0 ? -99 : H + 99); g.lineTo(-60, m < 0 ? -99 : H + 99); g.closePath(); g.translate(m * v, -m * v * -.42); g.clip(); g.drawImage(hoja.canvas, 0, 0); g.restore(); }
    if (d > -.02) { const n = clamp(d / .09) * (pts.length - 1), z = 26 * Math.exp(-max(0, d) * 1.6) + 9; g.lineJoin = "miter"; for (const borde of [30, 0]) { g.strokeStyle = borde ? TINTA.fondo : TINTA.letra; g.lineWidth = z * (1 + .6 * pulso(t)) + borde; g.beginPath(); pts.forEach((p, i) => { if (i > n + 1) return; const a = pts[max(0, i - 1)], u = clamp(n - i + 1); g[i ? "lineTo" : "moveTo"](lerp(a[0], p[0], u), lerp(a[1], p[1], u)); }); g.stroke(); } }
    if (d >= 0 && d < .07) { g.globalCompositeOperation = "difference"; g.fillStyle = "#fff"; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over"; } },
  late(t, f) {                                               // ecos de la frase que se abren con cada golpe
    hoja.clearRect(0, 0, W, H); pinta(hoja, t, f, [W * .16, H * (ALTO ? .17 : .2), W * .68, H * (ALTO ? .54 : .56)]); const p = pulso(t); for (let k = 7; k >= 0; k--) { const z = 1 + k * (.05 + .075 * p); g.save(); g.globalAlpha = k ? .5 * (1 - k / 8) : 1; g.translate(W / 2, H * (ALTO ? .44 : .48)); g.scale(z, z); g.translate(-W / 2, -H * (ALTO ? .44 : .48)); g.drawImage(hoja.canvas, 0, 0); g.restore(); } } };
const TODAS = { ...ESTILO, ...(typeof ESCENAS === "undefined" ? {} : ESCENAS) };
function dibuja(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.fillStyle = TINTA.fondo; g.fillRect(0, 0, W, H); escucha(t);
  const o = toma(t), f = frase(t), pinta_ = TODAS[o.escena]; if (!pinta_) throw new Error(`Tipografía no tiene la escena ${o.escena}`);
  if (f) { g.save(); pinta_(t, f, o); g.restore(); }
  else { const n = 24; for (let i = 0; i < n; i++) { const h = H * .7 * banda(MIX, t, i % NB) + 4; g.fillStyle = i % 5 === 2 ? TINTA.golpe : TINTA.letra; g.fillRect(W * .05 + i * W * .9 / n, (H - h) / 2, W * .9 / n - 14, h); } }
}
