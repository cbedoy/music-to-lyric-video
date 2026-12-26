// Pintura al óleo: cada cuadro se dibuja como boceto y se vuelve a pintar con pinceladas. Escenas: habitacion, lago, tormenta.
const OLEO = { noche: "#101c3c", azul: "#27508f", claro: "#86b4cf", tierra: "#4a2a26", rojo: "#b8452f", oro: "#f0ae45", luz: "#ffe7ad", letra: "#fff1d2", ...(typeof COLORES === "undefined" ? {} : COLORES) };
const PO = {};
PO.trazos = GLSL + `uniform sampler2D S, Tx; uniform vec3 uVort[4]; uniform float uViva;
float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
float rumbo(vec2 c,float lod,out float fuerza){vec2 e=vec2(14.)/R;float x=lum(textureLod(S,c/R+vec2(e.x,0),lod).rgb)-lum(textureLod(S,c/R-vec2(e.x,0),lod).rgb),y=lum(textureLod(S,c/R+vec2(0,e.y),lod).rgb)-lum(textureLod(S,c/R-vec2(0,e.y),lod).rgb);
 fuerza=length(vec2(x,y));vec2 d=vec2(cos((fbm(c/R.y*2.2)-.5)*5.),sin((fbm(c/R.y*2.2)-.5)*5.))*.10;vec2 b=vec2(-y,x);if(dot(b,d)<0.)b=-b;d+=b*2.2;
 for(int i=0;i<4;i++){vec2 v=c/R.y-uVort[i].xy;float w=uVort[i].z*exp(-dot(v,v)*7.);vec2 q=vec2(-v.y,v.x)/(length(v)+.02);if(dot(q,d)<0.)q=-q;d+=q*w;}return atan(d.y,d.x);}
void capa(vec2 px,float celda,float largo,float ancho,float lod,float paso,float sem,inout vec4 col){
 vec2 g0=floor(px/celda);float mejor=-1.;vec4 gana=col;
 for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 id=g0+vec2(i,j);float vida=floor(T*uViva+h21(id+sem)*7.);vec2 r=h22(id*1.7+sem+vida*3.1);vec2 c=(id+r)*celda;float pr=h21(id*2.3+sem*5.+vida);
  if(pr<mejor)continue;float f;float a=rumbo(c,lod,f)+(r.x-.5)*.5;if(paso>0.&&f<paso&&r.y>.22)continue;
  vec2 d=px-c;float co=cos(a),si=sin(a);vec2 q=vec2(d.x*co+d.y*si,-d.x*si+d.y*co);q.y+=q.x*q.x*.0035*(r.y-.5)*40./celda;float L=largo*(.65+.6*r.x),A=ancho*(.7+.5*r.y);
  float cerda=vn(vec2(q.x*.035,q.y*1.15)+id*7.);float bx=1.-smoothstep(L*(.72+.28*cerda),L*(.86+.28*cerda),abs(q.x)),by=1.-smoothstep(A*.78,A,abs(q.y)+cerda*A*.22);float al=bx*by;if(al<.35)continue;
  vec3 t=textureLod(S,c/R,lod).rgb;t*=.86+.28*h21(id+sem*3.);t+=(vec3(h21(id+1.),h21(id+2.),h21(id+3.))-.5)*.075;t=mix(vec3(lum(t)),t,1.18);t*=.90+.2*cerda;
  float alto=.35+.4*cerda+.35*smoothstep(.45,.95,abs(q.y)/A)+.2*smoothstep(.5,1.,q.x/L);mejor=pr;gana=vec4(mix(col.rgb,t,al),mix(col.a,alto,al));}
 col=gana;}
void main(){vec2 px=gl_FragCoord.xy;vec4 c=vec4(textureLod(S,px/R,3.).rgb*.8,.2);
 capa(px,58.,74.,25.,4.,0.,1.,c);capa(px,31.,42.,13.,2.5,.012,11.,c);capa(px,17.,24.,6.5,1.2,.045,23.,c);
 vec2 w=px+vec2(fbm(px*.012)-.5,fbm(px*.012+9.)-.5)*13.+(vn(px*vec2(.02,.35))-.5)*5.;vec2 u=w/R;vec3 m=texture(Tx,u).rgb;float halo=textureLod(Tx,u,5.6).r+textureLod(Tx,u,4.4).b;c.rgb*=1.-.55*clamp(halo*1.7,0.,1.);
 float k=max(m.r,m.b),ce=.5+(vn(px*vec2(.012,.22)+3.)-.5)*.62+(vn(px*vec2(.03,.6))-.5)*.25;float a=smoothstep(.30,.62,k-(1.-ce)*.16);if(a>0.){vec3 tinta=m.b>m.r?vec3(${hex(OLEO.oro).map(v => (v / 255).toFixed(3))}):vec3(${hex(OLEO.letra).map(v => (v / 255).toFixed(3))});tinta*=.84+.24*ce;tinta+=vec3(.05,.0,-.05)*(vn(px*.02)-.5)*2.;c=mix(c,vec4(tinta,.75+.6*ce+.5*(1.-smoothstep(.6,1.,k))),a);}
 O=c;}`;
PO.barniz = GLSL + `uniform sampler2D A; void main(){vec2 px=gl_FragCoord.xy,e=1./R;vec4 c=texture(A,px*e);float hx=texture(A,(px+vec2(1.2,0))*e).a-texture(A,(px-vec2(1.2,0))*e).a,hy=texture(A,(px+vec2(0,1.2))*e).a-texture(A,(px-vec2(0,1.2))*e).a;
 float tela=(sin(px.x*2.1)*sin(px.y*2.1))*.035*(1.-smoothstep(.3,.9,c.a));vec3 n=normalize(vec3(-hx*1.5+tela,-hy*1.5+tela,1.));float l=dot(n,normalize(vec3(-.5,.65,.75)));vec3 k=c.rgb*(.42+.80*l);k+=vec3(1.,.96,.86)*pow(max(dot(n,normalize(vec3(-.32,.42,1.))),0.),42.)*.055;
 vec2 d=px*e-.5;k*=1.-.55*smoothstep(.3,.95,length(d)*1.25);O=vec4(k,1);}`;
const MO = motor(PO), FO = MO.destino(W, H), TS = MO.textura(), TL = MO.textura(), boceto = ALTO ? lienzo(540, 960) : lienzo(960, 540), letraO = lienzo(W, H);
const b = boceto, tinte = (y0, y1, paradas, x0 = 0, x1 = 0) => { const q = b.createLinearGradient(x0, y0, x1, y1); paradas.forEach(([p, c]) => q.addColorStop(p, c)); return q; };
const foco = (x, y, r, c, a = 1) => { const q = b.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, css(hex(c), a)); q.addColorStop(1, css(hex(c), 0)); b.fillStyle = q; b.fillRect(x - r, y - r, r * 2, r * 2); };
const caja = (x, y, w, h, c) => { b.fillStyle = c; b.fillRect(x, y, w, h); }, poli = (c, ...p) => { b.fillStyle = c; b.beginPath(); p.forEach((q, i) => i ? b.lineTo(...q) : b.moveTo(...q)); b.closePath(); b.fill(); };
const figura = (p, x, y, h, c, otra) => { b.save(); b.transform(h, 0, 0, h, x, y); b.fillStyle = c; cuerpo(b, p, otra); b.restore(); };
// En vertical el boceto mide 540x960: `marco` = [acercamiento, x, y] de la esquina, en las medidas de siempre, y el cielo (LEJOS) y el suelo (BAJO) siguen más allá de 0 y 540.
const LEJOS = ALTO ? 420 : 0, BAJO = ALTO ? 960 : 540, MARCO = { habitacion: [1, 388, -260], lago: [1, 150, -250], tormenta: [.82, 151, -387] }, ARRIBA = [.06, .09, .94, .36];
const sigue = (x0, y0, x1, y1) => ALTO ? [x0 + (x1 - x0) * (BAJO - y0) / (y1 - y0), BAJO] : [x1, y1];
const tapa = (y0, y1) => b.fillRect(ALTO ? -400 : 0, y0 || -LEJOS, ALTO ? 1800 : 960, (y1 === 540 ? BAJO : y1) - (y0 || -LEJOS));
// Cada escena pinta el boceto de 960x540 y regresa { caja: zona de la letra en 0..1, vort: remolinos [x, y, fuerza] en alturas }.
const CUADROS = {
  habitacion(t, k) {
    b.fillStyle = tinte(0, 540, [[0, "#17284f"], [.6, "#2c4274"], [1, "#22305c"]]); tapa(0, 540); foco(790, 170, 420, OLEO.claro, .5);
    poli(tinte(400, 540, [[0, "#5b3430"], [1, "#2a1a24"]]), [0, 420], [960, 420], [960, BAJO], [0, BAJO]); caja(690, 58, 206, 262, "#3b2430"); caja(702, 70, 182, 238, tinte(70, 308, [[0, "#1c3f7e"], [.55, "#5f93bf"], [1, "#e6b878"]]));
    b.fillStyle = OLEO.luz; b.beginPath(); b.arc(850 - k * 8, 112, 23, 0, 7); b.fill(); foco(850 - k * 8, 112, 90, OLEO.luz, .7); for (let i = 0; i < 9; i++) caja(704 + i * 20, 262 - rnd(i) * 40, 18, 60, "#1c2c50");                    // sin barras: detrás de una persona, una línea sobre la cabeza se lee como soga
   
    const v = sin(t * .8) * 9; poli("#a8432f", [664, 36], [716, 36], [706 + v, 200], [728 + v * 1.4, 372], [660, 372]); poli("#8c3428", [872, 36], [930, 36], [930, 372], [862 + v, 372], [884 + v * .6, 200]);
    poli("rgba(255,225,160,.32)", [560, 420], [780, 420], sigue(780, 420, 560, 540), sigue(560, 420, 300, 540)); caja(396, 306, 22, 160, "#38201f"); poli("#d9cdb6", [410, 392], [724, 384], [752, 446], [404, 460]); poli("#8fa3bd", [404, 452], [752, 438], [752, 486], [404, 500]); poli("#f2e7cc", [424, 366], [506, 360], [514, 394], [426, 400]);
    poli("rgba(10,16,34,.7)", [754, 474], [796, 474], sigue(796, 474, 700, 540), sigue(754, 474, 600, 540)); figura(parado(t, 1), 778, 478, 300, "#0b1226"); b.strokeStyle = "rgba(255,226,160,.8)"; b.lineWidth = 4; b.beginPath(); b.moveTo(794, 176); b.quadraticCurveTo(808, 240, 800, 320); b.stroke();
    for (let i = 0; i < 26; i++) { const u = i / 26 , y = 300 - u * 230 - (t * 16 % 9), x = 780 - u * 150 + sin(u * 6 - t * .9) * 34 * u; foco(x, y - 130 + u * 90, 10 + u * 34, i % 3 ? OLEO.claro : OLEO.luz, .22 * (1 - u * .6)); }
    return { caja: [.045, .08, .64, .60], vort: [[1.574, .79, 1.2], [.35, .72, .5], [1.25, .42, .4], [0, 0, 0]] }; },
  lago(t, k) {
    b.fillStyle = tinte(0, 330, [[0, "#12305c"], [.45, "#3f7ea3"], [.8, "#e3a765"], [1, "#f4cf8c"]]); tapa(0, 330); for (let i = 0; i < (ALTO ? 18 : 9); i++) foco((i * 137 + t * 7) % 1100 - 70, 60 - LEJOS * .8 * rnd(i + 30) + rnd(i) * 170, 60 + 60 * rnd(i + 4), i % 2 ? "#f2d9b0" : "#2a5c8c", .4);
    for (let i = 0; i < 46; i++) { const x = i * 21, c = Math.exp(-(((x - 610) / 170) ** 2)), h = 14 + 40 * rnd(i * 7) + c * 120 * rnd(i * 3 + 1); caja(x, 322 - h, 20, h, i % 3 ? "#22345c" : "#30477a"); for (let j = 0; j < h / 11; j++) if (rnd(i * 13 + j) > .55) caja(x + 4 + 8 * rnd(j + i), 318 - j * 11, 5, 5, OLEO.luz); }
    b.fillStyle = tinte(320, 540, [[0, "#e0a467"], [.18, "#4d86a4"], [.6, "#23507f"], [1, "#142c55"]]); tapa(320, 540); for (let i = 0; i < 90; i++) { const y = 324 + (i * 2.4) ** 1 , x = rnd(i * 5) * 960 + sin(t * .9 + i) * 14; caja(x, y, 30 + 90 * rnd(i + 2) * (y - 300) / 200, 3, rnd(i * 11) > .5 ? "#f1c27c" : "#8fc0d2"); }
    poli("#e9eef0", [0, 466], [260, 430], [560, 452], [960, 486], [960, BAJO], [0, BAJO]); poli("#a9c1d3", [0, 500], [330, 470], [960, 520], [960, BAJO], [0, BAJO]);
    const x = 250 + k * 90, h = 178 - k * 30, y = 474; poli("rgba(40,66,110,.6)", [x - 6, y], [x + 14, y], sigue(x + 14, y, x - 80, 536), sigue(x - 6, y, x - 130, 536)); figura(camina(t * 1.7, 1), x, y, h, "#141c38"); poli(OLEO.rojo, [x - h * .05, y - h * .82], [x + h * .05, y - h * .82], [x + h * .03, y - h * .74], [x - h * (.26 + .05 * sin(t * 3)), y - h * (.70 + .05 * sin(t * 4))], [x - h * .05, y - h * .76]);
    for (let i = 0; i < (ALTO ? 110 : 60); i++) { const yy = (rnd(i) * BAJO + t * (26 + 30 * rnd(i + 5))) % BAJO - LEJOS * .6; b.fillStyle = "#f6f3e8"; b.beginPath(); b.arc((rnd(i * 3) * 960 + sin(t + i) * 20 + 960) % 960, yy, 1.6 + 1.6 * rnd(i + 1), 0, 7); b.fill(); }
    return { caja: [.05, .07, .95, .50], vort: [[.4, .8, .6], [1.25, .86, .7], [0, 0, 0], [0, 0, 0]] }; },
  tormenta(t, k, o) {
    const p = nivel(MIX, t); b.fillStyle = tinte(0, 540, [[0, "#0c1734"], [.5, "#27497c"], [.72, "#7a5a74"], [1, "#1b2b50"]]); tapa(0, 540); const B = ALTO ? 100 : 0, C = ALTO ? 80 : 0; for (let i = 0; i < (ALTO ? 44 : 26); i++) foco((i * 97 + t * 22) % 1160 - 100, 40 - LEJOS * rnd(i + 50) + rnd(i) * 260, 50 + 80 * rnd(i + 3), ["#4d86b8", "#13244c", "#9fc3d6", "#33406f"][i % 4], .5);
    for (const [x, d] of [[300, 1], [660, -1]]) { for (let r = 9; r > 0; r--) { b.strokeStyle = ["#f0b24c", "#1a2e5c", "#7fb3d0"][r % 3]; b.lineWidth = 8; b.beginPath(); b.ellipse(x, 372, 22 + r * 13, 10 + r * 6.4, d * .12, t * d * .8 + r, t * d * .8 + r + 4.4); b.stroke(); } foco(x, 372, 64 + 34 * p, OLEO.oro, .95); b.fillStyle = OLEO.luz; b.beginPath(); b.arc(x, 372, 22 + 8 * p, 0, 7); b.fill(); b.fillStyle = "#101a33"; b.beginPath(); b.arc(x + sin(t * .7) * 5, 372, 10 + 3 * p, 0, 7); b.fill(); }
    poli("#101a33", [0, BAJO], [0, 494], [150, 474], [300, 492], [470, 470], [640, 494], [820, 472], [960, 492], [960, BAJO]); foco(200 + B, 505 + C, 120, OLEO.luz, .55); { const m = sin(t * 1.1) * 5; poli("#0a1022", [128 + B, 494 + C + m], [274 + B, 490 + C - m], [250 + B, 520 + C], [152 + B, 520 + C]); figura(parado(t, 1), 204 + B, 502 + C, 80, "#0a1022"); }
    for (const a of (o.rayos || []).map(r => Array.isArray(r) ? r[0] : r)) { const d = t - a; if (d < 0 || d > .8) continue; const f = Math.exp(-d * 5); b.fillStyle = `rgba(220,235,255,${f * .55})`; tapa(0, 540); b.strokeStyle = `rgba(255,248,214,${clamp(f * 1.6)})`; for (const [x0, x1] of [[300, 214 + B], [660, 226 + B]]) { b.lineWidth = 9; b.beginPath(); b.moveTo(x0, 372); for (let i = 1; i < 7; i++) b.lineTo(lerp(x0, x1, i / 7) + (rnd(i + a) - .5) * 52, lerp(372, 410 + C, i / 7) + (rnd(i * 2 + a) - .5) * 40); b.lineTo(x1, 412 + C); b.stroke(); } }
    return { caja: [.06, .05, .94, .58], vort: [[.555, .31, 3], [1.222, .31, 3], [.2, .85, 1.2], [1.5, .8, 1.2]] }; } };
const GALERIA = { ...CUADROS, ...(typeof ESCENAS === "undefined" ? {} : ESCENAS) };
const zona = lienzo(1600, 800);
function dibuja(t) {
  escucha(t); const o = toma(t), pinta = GALERIA[o.escena]; if (!pinta) throw new Error(`Pintura no tiene la escena ${o.escena}`);
  b.setTransform(1, 0, 0, 1, 0, 0); b.globalAlpha = 1; b.globalCompositeOperation = "source-over"; b.lineCap = b.lineJoin = "round"; b.save();
  // Una escena propia sin `marco` se recorta por el centro: nada se estira.
  const [cerca, mx, my] = o.marco || (ALTO && MARCO[o.escena] || [960 / 540, 480 - 270 * 540 / 960, 0]); if (ALTO) { b.scale(cerca, cerca); b.translate(-mx, -my); }
  const z = pinta(t, avance(t, o), o); b.restore(); if (ALTO) z.vort = z.vort.map(([x, y, f]) => [(x * 540 - mx) * cerca / 960, 1 - ((1 - y) * 540 - my) * cerca / 960, f]);
  const f = frase(t), [x0, y0, x1, y1] = o.caja || (ALTO ? ARRIBA : z.caja), w = (x1 - x0) * W, h = (y1 - y0) * H; zona.canvas.width = Math.round(w); zona.canvas.height = Math.round(h);
  compone(zona, f, zona.canvas.width, zona.canvas.height, { fuente: "900 200px 'Playfair Display'", mayus: false, alto: 205, espacio: 52, tope: 1.5, pon(c, q, x, y, an) { const d = (t - q[1]) / clamp((q[2] - q[1]) * .7, .16, .5); if (d <= 0) return; c.beginPath(); c.moveTo(x - 40, y - 230); c.lineTo(x - 40 + (an + 120) * clamp(d), y - 230); c.lineTo(x - 70 + (an + 120) * clamp(d), y + 90); c.lineTo(x - 40, y + 90); c.clip(); c.fillStyle = c.strokeStyle = q[3] ? "#00f" : "#f00"; c.lineWidth = 5; c.fillText(q[0], x, y); c.strokeText(q[0], x, y); } });
  letraO.fillStyle = "#000"; letraO.fillRect(0, 0, W, H); letraO.drawImage(zona.canvas, x0 * W, y0 * H); MO.sube(TS, b); MO.sube(TL, letraO);
  MO.pasa("trazos", FO, { T: t, uViva: 1.4, uVort: z.vort }, { S: TS, Tx: TL }); MO.pasa("barniz", null, { T: t }, { A: FO }); g.drawImage(MO.canvas, 0, 0);
}
