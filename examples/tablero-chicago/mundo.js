// Tablero de paletas. Cada paleta guarda un color o una letra; `estado` dice cuál en el segundo t y `paleta_` dibuja el giro entre el anterior y el actual.
const NC = ALTO ? 34 : 60, NR = ALTO ? 44 : 24, CW = W / NC, CH = H / NR, PASO = .11;
const TONOS = { n: "#17181a", g: "#3a3d41", h: "#777c80", c: "#e9e4d6", a: "#f4c531", r: "#d8372c", v: "#7d1a1d", z: "#3f86c9", o: "#1d3f66" };
const FILA = ALTO ? 24 : 15, dentro = (x, y) => x >= 0 && x < NC && y >= 0 && y < NR;
const CLAVE_ = f => f.w.map(w => limpia(w[0]).toLowerCase()).join(" ");
// Renglones de la frase, en letras de dos por dos paletas.
const cupo = Math.floor(NC / 2) - 2, puestas = new Map();
function pon(f) { if (puestas.has(f)) return puestas.get(f); const m = new Map(); let x = 0, y = 0;
  for (const w of f.w) { const s = limpia(w[0]).toUpperCase(); if (x && x + s.length > cupo) { x = 0; y++; } [...s].forEach((l, i) => m.set((x + i) + "," + y, [l, w[1] - .12 + i * .022, w[3]])); x += s.length + 1; }
  puestas.set(f, { m, filas: y + 1 }); return puestas.get(f); }
// ---------- dibujos hechos de color: devuelven un tono para la paleta (x, y) ----------
const UX = x => (x + .5 - NC / 2) * CW / 1000, UY = (y, cy = ALTO ? .34 : .31) => (y + .5 - NR * cy) * CH / 1000;
function humo(x, y, t) { const u = UX(x) * 3.2, v = UY(y) * 3.2, s = noise(u * 1.3 + 9 + noise(v * 1.1 + t * .5) * 1.6) + noise(v * 1.7 + t * .9 + noise(u * 2.1) * 1.3) * .9, a = s - Math.abs(u + .5 * sin(v * 1.4 + t * .4)) * .75 + .45; return a > .75 ? "c" : a > .35 ? "h" : a > .02 ? "g" : "n"; }
function labios(x, y, t) { const u = UX(x) / .62, v = UY(y) / .62, abre_ = .035 + .16 * nivel(VOZ, t), k = Math.max(0, 1 - u * u); if (abs(u) > 1) return "n";
  const arco = .23 * k ** .75 * (1 - .30 * Math.exp(-u * u * 38)), abajo = .27 * k ** .62, m = abre_ * k ** .8, w = v + .04 * cos(u * 5);
  if (w < -arco - m || w > abajo + m) return "n"; if (abs(w) < m) return w < -m * .35 ? "c" : "n"; if (abs(abs(w) - m) < .035) return "v"; return w > 0 && w < m + .14 && abs(u + .12) < .34 && w > m + .08 ? "c" : w < 0 ? "r" : abs(u) > .72 ? "v" : "r"; }
function rio(x, y, t) { const s = Math.floor(x / 2), r = rnd(s * 7.7), largo = 5 + r * 9, q = ((y - t * (11 + r * 9) + r * 90) % (NR + largo)); const d = ((q % (NR + largo)) + NR + largo) % (NR + largo); return d < 1.2 ? "c" : d < largo * .5 && r > .25 ? "z" : d < largo && r > .25 ? "o" : "n"; }
function rayo(x, y, t) { const p = Math.floor(t * 2.2), cx = NC * (.2 + .6 * rnd(p)) , q = cx + (noise(y * .55 + p * 13) * 9 + (y / NR - .5) * 12 * (rnd(p + 3) - .5)), d = abs(x - q), e = (t * 2.2) % 1; if (d < 1) return e < .55 ? "a" : "g"; if (d < 2.2) return e < .3 ? "c" : "n"; return e < .12 ? "g" : "n"; }
function tren(x, y, t, a, z) { const f = (t - a) / (z - a), k = .10 + 1.5 * f ** 2.2, u = UX(x) / k, v = (UY(y) + .02) / k; const lado = Math.max(abs(u) / .92, abs(v) / 1.02); if (lado > .32) return abs(abs(u) - (.10 + .55 * Math.max(0, v))) < .05 && v > .3 ? "g" : "n"; if (v < -.02 && v > -.2 && abs(u) < .22) return abs(u) < .02 ? "g" : "o"; if (Math.hypot(abs(u) - .18, v - .16) < .075) return "a"; return v > .24 ? "v" : lado > .28 ? "g" : "h"; }
function olas(x, y, t) { const b = banda(MIX, t - Math.hypot(x - NC / 2, (y - NR / 2) * 1.4) * .018, Math.floor(abs(x - NC / 2) / (NC / 2) * 9)); return b > .72 ? "a" : b > .52 ? "r" : b > .36 ? "v" : b > .22 ? "g" : "n"; }
function dibujo(x, y, t) { const f = frase(t) || LETRA.find(l => l.a > t) , s = f ? CLAVE_(f) : "";
  if (!frase(t)) { const antes = LETRA.filter(l => l.z <= t).at(-1), hueco = (f ? f.a : 194.6) - (antes ? antes.z : 0); if (hueco > 4) return t < 29 ? humo(x, y, t) : olas(x, y, t); }
  if (/labios|ciudad/.test(s)) return labios(x, y, t); if (/rayos|estalla|sientes/.test(s)) return rayo(x, y, t); if (/lágrimas|ríos|mente|suficiente/.test(s)) return rio(x, y, t); if (/ella/.test(s)) return tren(x, y, t, f.a - .3, f.z + .3); return humo(x, y, t); }
// Qué muestra cada paleta: [tono] o [letra, clave].
function estado(x, y, t) {
  const f = frase(t), alto = f ? pon(f).filas * 2 : 0;
  if (y < 2) return x % 2 || y ? null : cabeza(x / 2, t);
  if (f && y >= FILA && y < FILA + alto) { if (x % 2 || (y - FILA) % 2) return null; const q = pon(f).m.get((x / 2 - 1) + "," + (y - FILA) / 2); return q && t >= q[1] ? [q[0], q[2]] : ["", 0]; }
  if (f && (y === FILA - 1 || y === FILA + alto)) return "n"; return dibujo(x, y, t); }
function cabeza(i, t) { const m = Math.floor(t / 60), s = Math.floor(t % 60), hora = String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0"), aviso = t < 93 ? "DEMORADO" : t < 150 ? "ABORDANDO" : "SALIÓ", tira = ALTO ? " CHICAGO " + hora : " CHICAGO    " + hora + "    " + aviso; return [tira[i] && tira[i] !== " " ? tira[i] : "", tira.slice(i).length <= aviso.length && !ALTO ? 1 : 0]; }
const igual = (a, b) => typeof a === "string" || typeof b === "string" || !a || !b ? a === b : a[0] === b[0] && a[1] === b[1];
// Media paleta: arriba o abajo de la bisagra.
function media(e, x, y, w, h, arriba) { g.save(); g.beginPath(); g.rect(x, arriba ? y : y + h / 2, w, h / 2); g.clip(); const letra = typeof e !== "string"; g.fillStyle = letra ? "#222427" : TONOS[e]; g.beginPath(); g.roundRect(x, y, w, h, w * .09); g.fill();
  if (letra && e[0]) { g.fillStyle = e[1] ? TONOS.a : TONOS.c; g.font = `700 ${h * .80}px 'Oswald'`; g.textAlign = "center"; g.textBaseline = "alphabetic"; g.fillText(e[0], x + w / 2, y + h * .79); }
  g.fillStyle = arriba ? "rgba(255,255,255,.055)" : "rgba(0,0,0,.16)"; g.fillRect(x, y, w, h); g.restore(); }
function paleta_(x, y, w, h, antes, ahora, k) { const a = w * .045; x += a; y += a; w -= 2 * a; h -= 2 * a;
  if (k >= 1) { media(ahora, x, y, w, h, true); media(ahora, x, y, w, h, false); }
  else { media(ahora, x, y, w, h, true); media(antes, x, y, w, h, false); const m = y + h / 2, e = abs(cos(k * PI)); g.save(); g.translate(0, m); g.scale(1, Math.max(.04, e)); g.translate(0, -m); media(k < .5 ? antes : ahora, x, y, w, h, k < .5); g.fillStyle = `rgba(0,0,0,${.45 * (1 - e)})`; g.fillRect(x, k < .5 ? y : m, w, h / 2); g.restore(); }
  g.fillStyle = "rgba(0,0,0,.75)"; g.fillRect(x, y + h / 2 - Math.max(1, h * .012), w, Math.max(2, h * .024)); }
function dibuja(t) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.fillStyle = "#0a0a0b"; g.fillRect(0, 0, W, H);
  for (let y = 0; y < NR; y++) for (let x = 0; x < NC; x++) { const fase = rnd(x * 3.1 + y * 17.3) * PASO, n = Math.floor((t - fase) / PASO), k = (t - fase) / PASO - n, ahora = estado(x, y, Math.max(0, n * PASO + fase));
    if (ahora === null) continue; const antes = estado(x, y, Math.max(0, (n - 1) * PASO + fase)), grande = typeof ahora !== "string"; if (!grande && antes === null || grande && typeof antes === "string") { paleta_(x * CW, y * CH, CW * (grande ? 2 : 1), CH * (grande ? 2 : 1), grande ? ["", 0] : "n", ahora, k); continue; }
    paleta_(x * CW, y * CH, CW * (grande ? 2 : 1), CH * (grande ? 2 : 1), antes, ahora, igual(antes, ahora) ? 1 : k); }
  const l = g.createLinearGradient(0, 0, 0, H); l.addColorStop(0, "rgba(255,240,205,.10)"); l.addColorStop(.5, "rgba(255,240,205,0)"); l.addColorStop(1, "rgba(0,0,0,.28)"); g.fillStyle = l; g.fillRect(0, 0, W, H); }
