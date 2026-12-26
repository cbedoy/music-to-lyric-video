// Al Pasar: arriba camina una persona, abajo siempre van dos. Solo la película; las piezas son de lyricvideo/lienzo.js
//            cenit      resplandor  sol        suelo      sombra
const HORA = [["#0d1233", "#141a3f", "#ffd98a", "#10153a", "#0b0f2c"],   // 0 antes de empezar
              ["#8a3a2a", "#dc8a30", "#ffe3a6", "#dd8a35", "#1e2552"],   // 1 tarde
              ["#5a2340", "#ea6632", "#ffc65a", "#c25a30", "#1b1f4a"],   // 2 atardecer
              ["#241f52", "#c04a3e", "#ff8a45", "#6a2f4c", "#14173c"],   // 3 ocaso
              ["#0c1130", "#25356f", "#c9d4f5", "#141a41", "#070a20"],   // 4 noche
              ["#2b3264", "#ee9458", "#ffdc94", "#a4574a", "#1a1f48"]].map(r => r.map(hex));  // 5 alba
// ---------- película ----------
const PULSO = .54545, beat = t => (t - 4.772) / PULSO;                    // 110 por minuto, primer golpe en 4.772
const noche = t => key(t, [[164, 0], [181, 1], [207, 1], [215, 0]]);
function escena(t) {
  const b = beat(t), dias = hump(t, 22.2, 23.2, 30.2, 31.6), D = (t - 22.3) / 2.25;                       // cuatro días en nueve segundos
  const hora = key(t, [[1.4, 0], [4.2, 1], [22, 1.1], [31, 1.25], [57, 1.9], [75, 2.15], [92, 2.5], [100, 3], [107, 2.55], [112, 1.6], [130, 1.7], [146, 2.1], [168, 3], [182, 4], [206, 4], [216, 5]]);
  const e = { t, b, dias, hora: dias ? lerp(hora, 1.9 + 2.1 * (.5 - .5*cos(D * 2*PI)), dias) : hora };
  // sol
  let sx = key(t, [[0, 1330], [39, 1330], [57, 1450], [107, 1400], [112, 1300], [146, 960], [200, 960], [208, 1330]]);
  let sy = key(t, [[1.2, 960], [5, 640], [22, 660], [57, 690], [75, 735], [100, 830], [107, 700], [112, 430], [130, 470], [146, 560], [174, 1150], [205, 1150], [218, 500]]);
  e.sr = key(t, [[4, 150], [57, 165], [75, 190], [106, 190], [112, 190], [130, 210], [147, 340], [180, 340], [206, 150]]);
  if (dias) { sx = lerp(sx, 960 + sin(D*2*PI) * 700, dias); sy = lerp(sy, 760 - cos(D*2*PI) * 470, dias); }
  e.sx = sx; e.sy = sy;
  // quien vive
  e.gy = key(t, [[92, 790], [97, 1262], [105.8, 1262], [109.5, 830], [146, 850], [206, 850], [214, 645]]);
  e.alto = key(t, [[92, 245], [97, 660], [105.8, 660], [109.5, 190], [178, 180], [185, 235], [206, 235], [214, 250]]);
  e.x = t < 170 ? key(t, [[92, 800], [97, 960], [105.8, 960], [109.5, 360]]) : 360 + 600 * clamp((t - 179.6) / 4.9);
  const anda = max(hump(t, 39.3, 40.3, 56.4, 57.6), hump(t, 108.6, 109.6, 145.4, 146.6), hump(t, 179.2, 180, 184.2, 185)), senta = max(hump(t, 57.8, 60, 72.6, 74.6), hump(t, 147, 149.5, 177, 179.2)), abraza = hump(t, 87.8, 89, 91.6, 93), pecho = hump(t, 94, 97, 105.5, 108);
  const alcanza = max(hump(t, 31.2, 33, 37.5, 39), hump(t, 214, 216.5, 230, 231)), toma = max(hump(t, 15.6, 17.4, 37.8, 39.2), hump(t, 214, 216.5, 230, 231)), mira = hump(t, 109, 112, 212, 215);
  let p = parado(t); p = junta(p, { ...p, nod: -.3 }, mira);
  p = junta(p, { ...p, hands: [p.hands[0], [.21, -.5]] }, alcanza);
  p = junta(p, t > 107 ? { ...camina(b), nod: -.24 } : camina(b), anda); p = junta(p, sentado(t), senta); p = junta(p, abrazoSolo(b), abraza);
  if (t > 184) { const [a] = pareja(t, e.alto, 235, 0, 1, 0); p = junta(p, a, hump(t, 185, 187, 208.5, 212)); }
  p = junta(p, { ...p, hands: [[.05, -.67], [.03, -.64]], nod: .16 }, pecho);
  e.vivo = p;
  // sus dos sombras
  let A = junta(parado(t), camina(b), anda), C = mueve(junta(parado(t, -1, 2), camina(b, 1, 0), anda), .43);
  const juntas = [.215, -.5 + sin(t)*.006];
  A = junta(A, { ...A, hands: [A.hands[0], juntas] }, max(toma, anda)); C = junta(C, { ...C, hands: [juntas, C.hands[1]] }, max(toma, anda));
  const sB = mueve(sentado(t, 1, 1), -.4); A = junta(A, sentado(t), senta * (t < 100)); C = junta(C, { ...sB, nod: .2, lean: .2 }, senta * (t < 100));
  const db = t < 100 ? b - Math.round(beat(84)) : b - Math.round(beat(109.5)), [da, dc] = baile(db), danza = max(hump(t, 83.6, 85.2, 93, 95), hump(t, 105, 107, 179, 183.5));
  e.A = junta(A, mueve(da, t < 100 ? .2 : 0), danza); e.C = junta(C, mueve(dc, t < 100 ? .2 : 0), danza);
  e.velo = key(t, [[9.2, 0], [13.5, 1]]);                                                                 // la segunda sombra aparece
  e.vuelta = key(t, [[108.2, -1], [111.5, 1], [180, 1], [180.1, 1]]);                                     // -1 en el suelo, 1 de pie sobre la línea
  e.luz = max(ramp(t, 107, 110.5) * (1 - ramp(t, 211, 215)), hump(t, 88.6, 90.5, 93, 95));
  e.sesgo = clamp((e.x - sx) / 900, -1, 1) * -.55 * (1 - ramp(t, 107, 109));
  e.cx = key(t, [[107, e.x], [111.5, 1010], [128, 1060], [146, 960], [230, 960]]);
  e.ch = key(t, [[107, e.alto], [111.5, 560], [128, 600], [147, 660], [172, 690], [178, 620]]);
  e.cy = key(t, [[109, 0], [146, -10], [170, -60], [182, -160]]);
  // línea y paisaje
  e.voz = hump(t, 94, 97, 105.6, 108); e.lat = hump(t, 75, 77, 91.5, 93.5); e.amp = key(t, [[0, 5], [3, 16], [5, 6], [39, 6], [57, 5], [75, 4], [92, 8], [107, 16], [146, 12], [180, 9], [214, 8]]);
  e.monte = hump(t, 118, 121, 126.5, 129.5); e.loma = max(hump(t, 38, 42, 55, 58), hump(t, 107, 111, 119, 121), hump(t, 144, 149, 210, 215) * .8); e.mar = hump(t, 127, 130, 143, 147);
  e.pliegue = hump(t, 107, 111, 208, 214); e.flor = max(hump(t, 108, 111, 119, 122), hump(t, 148, 152, 176, 181) * .8, ramp(t, 209, 216));
  e.agua = max(hump(t, 57, 60, 73, 75.5), e.mar);
  e.petalos = key(t, [[8, 0], [14, .25], [22, .15], [75, .15], [89, .5], [100, .35], [108, 1], [122, .7], [150, .8], [176, .6], [190, .3], [215, .6]]);
  const v = 245*.38/PULSO; e.scroll = v * (clamp(t, 39.8, 57) - 39.8) + 132 * (clamp(t, 109, 146) - 109) + 24 * (clamp(t, 146, 210) - 146);
  e.noche = noche(t); e.rojo = max(hump(t, 108, 113, 185, 187), dias);
  return e;
}
const relieve = (e, x, k, z) => { const X = x + e.scroll * z + k * 977;
  return -e.loma * (noise(X * .0021) * 46 + noise(X * .0057 + 9) * 12) - e.monte * (1 - abs(noise(X * .0026 + 3))) ** 2 * (k ? 230 : 120) * z - e.mar * (sin(X * .0085 + e.t * 1.6 + k) * 24 + sin(X * .019 - e.t * 1.1 + k * 2) * 10); };
const suelo = (e, x) => e.gy + relieve(e, x, 0, 1) * (1 - hump(e.t, 38, 42, 55, 58) * .55);

function dibuja(t) {
  const e = escena(t), [cenit, brillo, sol, tierra, sombra] = paleta(HORA, e.hora), n = nivel(MIX, t), solc = mix(sol, hex('#d8432b'), e.rojo * .92), nv = nivel(VOZ, t);
  escucha(t, t < 107 ? .65 : 0);
  // cielo en anillos planos, como tintas de serigrafía
  g.globalAlpha = 1; g.fillStyle = css(cenit); g.fillRect(0, 0, W, H);
  for (let k = 8; k >= 0; k--) { g.fillStyle = css(mix(brillo, cenit, (k + .35) / 9)); g.beginPath(); g.arc(e.sx, e.sy, e.sr * 1.25 + 18 * n + k * (88 + 5 * banda(MIX, t, 0)), 0, 7); g.fill(); }
  // estrellas
  if (e.noche > 0 || t < 4) { const a = max(e.noche, 1 - ramp(t, 2, 4)); for (let i = 0; i < 170; i++) { const y = rnd(i + .3) * 830; g.fillStyle = css(CREMA, a * (.25 + .6 * rnd(i*3)) * (.7 + .3 * sin(t * (1 + rnd(i)) + i))); g.beginPath(); g.arc(rnd(i + .7) * W, y, 1.2 + 2.2 * rnd(i*7) ** 3 * 1.6, 0, 7); g.fill(); } }
  // sol con trama
  g.fillStyle = css(solc); g.beginPath(); g.arc(e.sx, e.sy, e.sr, 0, 7); g.fill();
  g.save(); g.clip(); g.globalAlpha = .1; g.fillStyle = lienzo.tr || (lienzo.tr = g.createPattern(TRAMA, 'repeat')); g.fillRect(e.sx - e.sr, e.sy + e.sr * .2, e.sr * 2, e.sr); g.restore();
  for (let k = 0; k < 6; k++) { const y = e.sy + e.sr * (.15 + k * .15), h = 3 + k * 2.6, half = Math.sqrt(max(0, e.sr ** 2 - (y - e.sy) ** 2)); g.fillStyle = css(brillo, .75); g.fillRect(e.sx - half, y, half * 2, h); }
  // cerros de atrás
  for (let k = 3; k > 0; k--) { const al = (28 + e.loma * 20 + e.monte * 70) * k * (1 - e.agua * .55), f = x => e.gy - 6 - al * (.55 + .45 * noise((x + e.scroll * .25 / k) * .0016 * (1 + e.monte) + k * 31)) + cuerda(x, t, k) * 1.5;
    g.fillStyle = css(mix(brillo, sombra, .28 + (3 - k) * .17)); traza(g, f, 10); g.lineTo(W + 20, H); g.lineTo(-20, H); g.fill(); }
  // suelo
  const vibra = x => cuerda(x, t) * e.amp * (.35 + .65 * sin(clamp(x / W) * PI)) + latido(e, x), linea = x => suelo(e, x) + vibra(x);
  g.fillStyle = css(tierra); traza(g, linea, 6); g.lineTo(W + 20, H + 10); g.lineTo(-20, H + 10); g.fill();
  if (e.agua > 0) for (let k = 0; k < 15; k++) { const y = e.gy + 14 + k * k * 1.15 + k * 5, w = (e.sr * (1.05 - k * .035)) * (.8 + .2 * sin(t * 1.7 + k * 1.9)); g.fillStyle = css(mix(solc, tierra, .25 + k * .03), e.agua * .8); g.beginPath(); g.ellipse(e.sx + sin(t * .9 + k * 1.3) * 16, y, max(10, w), 2.2 + k * .38, 0, 0, 7); g.fill(); }
  // pliegues: la misma línea repetida se vuelve paisaje
  if (e.pliegue > 0) for (let k = 1; k < 7; k++) { const y0 = e.gy + k * k * 5 + k * 17 + (1 - e.pliegue) * 260, f = x => y0 + relieve(e, x, k, 1 + k * .14) * (.75 - k * .06) + cuerda(x, t, k) * e.amp * .5;
    g.fillStyle = css(mix(tierra, sombra, k * .115)); traza(g, f, 9); g.lineTo(W + 20, H + 10); g.lineTo(-20, H + 10); g.fill(); traza(g, f, 9); g.strokeStyle = css(mix(CREMA, tierra, .3 + k * .07), .6 * e.pliegue); g.lineWidth = 2; g.stroke();
    if (e.flor > 0 && k > 1) flores(e, f, k, sombra); }
  // las dos sombras
  const quieta = e.vuelta < 0 || t > 211, fin = ramp(t, 211, 215);
  const base = suelo(e, e.x);
  if (t < 109.6 || t > 211) { const s = t > 200 ? 1 : -e.vuelta, alfa = t > 200 ? fin : 1, tono = css(mix(sombra, tierra, .12));
    g.globalAlpha = 1; const pone = c => c.setTransform(e.alto, 0, e.sesgo * e.alto, -e.alto * s, e.x, base + 3);
    if (e.luz < 1 || t > 200) for (const [p, o, a] of [[e.A, 0, 1], [e.C, 1, t > 200 ? 1 : e.velo]]) if (a > 0 && s > 0) { mask.setTransform(1,0,0,1,0,0); mask.globalCompositeOperation = "source-over"; mask.clearRect(0,0,W,H); mask.fillStyle = tono; pone(mask); cuerpo(mask, p, o); g.globalAlpha = a * alfa * .92 * (1 - .75 * e.luz * (t < 200)); g.drawImage(mask.canvas, 0, 0); g.globalAlpha = 1; }
    if (e.luz > 0 && t < 200 && s > 0) { lineasDeLuz(e, 5); deLuz(e, c => { pone(c); cuerpo(c, e.A, 0); cuerpo(c, e.C, 1); }, e.luz); } }
  // la línea
  const nace = ramp(t, 0, 2.6) * (W + 60); g.save(); g.beginPath(); g.rect(-20, 0, nace, H + 200); g.clip(); traza(g, linea, 5); g.lineJoin = "round"; g.strokeStyle = css(CREMA); g.lineWidth = 5; g.stroke(); g.restore();
  // de pie sobre la línea: bailan
  if (e.vuelta > -.2 && t < 184.5) { const s = max(.02, e.vuelta), alfa = e.luz, baja = ramp(t, 179.5, 184.5), y = lerp(base, suelo(e, e.cx), ramp(t, 109, 111)) + e.cy; if (s > .02) { lineasDeLuz(e);
    const h = lerp(e.ch, 235, baja), cx = lerp(e.cx, 960, baja), cy = lerp(y, suelo(e, 1060), baja); estela(e, e.C, cx, cy, h, s, alfa * (1 - baja * .5)); deLuz(e, c => { c.setTransform(h, 0, 0, h * s, cx, cy); cuerpo(c, e.C, 1); c.globalAlpha = 1 - ramp(t, 179, 182.5); if (c.globalAlpha > 0) cuerpo(c, e.A, 0); c.globalAlpha = 1; }, alfa); } }
  if (t > 178 && t < 216) aurora(e);
  // quien vive, con canto de luz
  const vy = suelo(e, e.x) + (e.gy > 1000 ? 0 : vibra(e.x) * .5), nv0 = ramp(t, 2.4, 4.2);
  if (nv0 > 0) { const canto = e.sx > e.x ? 1 : -1; g.save(); g.globalAlpha = nv0; for (const [dx, c] of [[canto * max(2.5, e.alto * .012), css(mix(sol, OCRE, .4))], [0, css(sombra)]]) { g.setTransform(e.alto, 0, 0, e.alto, e.x + dx, vy); g.fillStyle = c; cuerpo(g, e.vivo, 0); } g.restore(); }
  if (t >= 184.5 && t < 216) juntos(e, sombra, suelo);
  if (e.voz > 0) porDentro(e, vy, nv);
  if (e.flor > 0 && (t > 200 || e.pliegue > 0)) flores(e, x => suelo(e, x) + 12, 0, sombra);
  petalos(e);
  grano(t);
}
// el pulso sale de sus pies y corre por la línea
function latido(e, x) { if (e.lat <= 0) return 0; let y = 0; const d = abs(x - e.x);
  for (let k = 0; k < 5; k++) { const cuando = Math.floor(e.b / 2) * 2 - k * 2, r = (e.b - cuando) * 190, u = (d - r) / 30; if (abs(u) < 4 && r > 40) y += (-52 * Math.exp(-u*u*1.6) + 26 * Math.exp(-((u-1.5)**2)*2.2)) * max(0, 1 - r / 1500); } return y * e.lat; }
function flores(e, f, k, tono) { const paso = 74 + k * 16, z = 1 + k * .14, s0 = Math.floor((e.scroll * z - 60) / paso); g.globalAlpha = 1;
  for (let i = s0; i < s0 + (W + 160) / paso; i++) { const h = rnd(i * 1.7 + k * 57); if (h < .3) continue; const x = i * paso - e.scroll * z + h * 40, crece = clamp(e.flor * 1.7 - rnd(i + k) * .7), s = (6 + k * 2.6) * (.8 + h * .5) * crece; if (s < 1) continue;
    if (x > 1330 && k > 4) continue; flor(g, x + sin(e.t * 1.3 + i) * 3, f(x) - s * 2.1, s, i, css(mix(hex("#1d3a3a"), tono ? hex("#0f1c2c") : CREMA, .4))); } }
function petalos(e) { const N = Math.floor(95 * e.petalos); for (let i = 0; i < N; i++) { const v = 26 + 46 * rnd(i), x = ((rnd(i + .2) * 2300 + e.t * (18 + 30 * rnd(i*5)) - e.scroll * .5) % 2100 + 2100) % 2100 - 90 + sin(e.t * .8 + i) * 30, y = 1130 - ((rnd(i + .6) * 1250 + e.t * v) % 1250), s = 5 + 6 * rnd(i * 9);
    g.save(); g.translate(x, y); g.rotate(e.t * (.6 + rnd(i)) + i); g.scale(1, .35 + .65 * abs(sin(e.t * 1.2 + i))); g.fillStyle = css(mix(CORAL, OCRE, rnd(i * 3)), .9 * clamp((e.t < 108 ? y - 560 : y + 40) / 160)); g.beginPath(); g.moveTo(-s, 0); g.quadraticCurveTo(0, -s, s*1.2, 0); g.quadraticCurveTo(0, s, -s, 0); g.fill(); g.restore(); } }
// la voz suena por dentro
function porDentro(e, vy, nv) { const y0 = vy - .69 * e.alto, a = e.voz; g.save();
  for (let k = 0; k < 6; k++) { const r = ((e.t * 95 + k * 150) % 900); g.strokeStyle = css(OCRE, a * .34 * (1 - r / 900) * (.4 + nv)); g.lineWidth = 3; g.beginPath(); g.ellipse(e.x, y0, r * 1.25, r * .5, 0, 0, 7); g.stroke(); }
  g.restore(); lineasDeLuz(e); const dentro = ramp(e.t, 98.8, 102.5) * a;
  if (dentro > 0) deLuz(e, c => { c.setTransform(1,0,0,1,0,0); c.save(); c.beginPath(); c.setTransform(e.alto, 0, 0, e.alto, e.x, vy); c.fillStyle = "#ffca70"; cuerpo(c, e.vivo, 0); c.setTransform(1,0,0,1,0,0); c.globalCompositeOperation = "destination-in"; const gr = c.createRadialGradient(e.x, y0, 10, e.x, y0, 120 + 260 * dentro); gr.addColorStop(0, "#fff"); gr.addColorStop(.6, "rgba(255,255,255,.75)"); gr.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = gr; c.fillRect(0, 0, W, H); c.restore(); }, dentro);
  g.save(); for (let k = -2; k <= 2; k++) { traza(g, x => y0 + k * 9 * a + cuerda(x, e.t, k * .25) * (30 + 70 * nv) * Math.exp(-(((x - e.x) / 620) ** 2)), 5); g.strokeStyle = css(k ? OCRE : CREMA, a * (k ? .5 : 1)); g.lineWidth = k ? 2.5 : 6; g.stroke(); } g.restore(); }
// de noche se ve que no es la única: cada quien tiene a alguien a su lado
//             x    estatura  la otra  sentados  lado
const OTROS = [[640, 150, 150, 0, 1], [1330, 92, 158, 0, 1], [350, 158, 150, 1, 1], [1600, 150, 156, 0, -1], [110, 96, 152, 0, 1], [1790, 150, 150, 1, -1]];
function juntos(e, sombra, piso) { const t = e.t, fin = 1 - ramp(t, 207.5, 212.5), luz = []; lineasDeLuz(e, 4.6);
  OTROS.forEach(([x, h, h2, st, d], k) => { const llega = ramp(t, 185.5 + k * 1.7, 187.5 + k * 1.7) * fin, sube = ramp(t, 187 + k * 1.7, 189.6 + k * 1.7); if (llega <= 0) return;
    const [a, b, sep] = pareja(t, h, h2, st, d, k), pie = piso(e, x) + 3; g.globalAlpha = llega;
    for (const [dx, c] of [[-2.2 * d * -1, css(OCRE)], [0, css(sombra)]]) { g.setTransform(h, 0, 0, h, x + dx, pie); g.fillStyle = c; cuerpo(g, a, k % 2); } g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
    if (sube > 0) luz.push([x + sep, pie, h2, b, sube, llega, 1 - k % 2]); });
  // la suya: del último paso del baile a tomarle la mano
  const [, b, sep] = pareja(t, e.alto, 235, 0, 1, 0), ya = ramp(t, 184.5, 187), f = junta({ ...e.C }, b, ya); luz.push([lerp(960, e.x + sep, ya), lerp(piso(e, 1060), piso(e, e.x + sep), ya) + 2, 235, f, 1, fin, 1]);
  deLuz(e, c => luz.forEach(([x, y, h, p, s, a, o]) => { c.globalAlpha = a; c.setTransform(h, 0, 0, h * s, x, y); cuerpo(c, p, o); c.globalAlpha = 1; }), 1); }
// sus voces quedan en el cielo
function aurora(e) { const a = hump(e.t, 183, 191, 206, 213); if (a <= 0) return; g.save(); g.globalCompositeOperation = "lighter";
  for (let k = 0; k < 15; k++) { const y0 = 170 + k * 25, f = x => y0 + sin(x * .0021 + e.t * .22 + k * .16) * 70 + sin(x * .0052 - e.t * .3 + k * .1) * 24 + cuerda(x, e.t * .6, k * .3) * 15; const gr = g.createLinearGradient(0, 0, W, 0), c = mix(k < 7 ? OCRE : CORAL, CREMA, .15 + .3 * rnd(k));
    gr.addColorStop(0, css(c, 0)); gr.addColorStop(.5 + .3 * sin(e.t * .25 + k * .3), css(c, .62 * a * (1 - k / 19))); gr.addColorStop(1, css(c, 0)); g.strokeStyle = gr; g.lineWidth = 2.6; traza(g, f, 8); g.stroke(); g.lineWidth = 16; g.globalAlpha = .13; g.stroke(); g.globalAlpha = 1; } g.restore(); }
