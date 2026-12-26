// Grabado y collage: tinta en papel, dos colores corridos y palabras recortadas. Se mueve a saltos, 12 veces por segundo. Escenas: ojo, labios, rayos.
const PAPEL = { papel: "#e9dfc8", tinta: "#17130f", golpe: "#d8321f", frio: "#2f6f86", ...(typeof COLORES === "undefined" ? {} : COLORES) };
const uno = c => hex(c).map(v => v / 255), PG = {};
PG.lamina = GLSL + `uniform float uModo, uP, uK, uFlash, uAbre; uniform vec2 uMira; uniform vec3 cP, cT, cG, cF; uniform sampler2D Tx;
float raya(float fase,float tono){float w=fract(fase)-.5;float an=clamp(1.-tono,0.,1.)*.5;float aa=clamp(fwidth(fase)*.9,.02,.5);return 1.-smoothstep(an-aa,an+aa,abs(w));}
float rasga(vec2 p,float s){return (fbm(p*5.+s)-.5)*.085+(vn(p*46.+s)-.5)*.013;}
float ojo(vec2 p,vec2 mira,float ab,float pul,out float dentro){                         // tinta de un ojo de ancho 2
 float up=.50*ab*(1.-p.x*p.x)*(1.+.18*p.x),lo=-.36*(1.-p.x*p.x)*(1.-.1*p.x);dentro=step(abs(p.x),1.)*step(lo,p.y)*step(p.y,up);float t;
 if(dentro>.5){vec2 q=p-mira;float r=length(q),a=atan(q.y,q.x);float som=smoothstep(.0,.22,up-p.y);
  if(r<.33){float pu=.12+.07*pul;if(r<pu)t=0.;else{float fib=raya(a*26./6.2832*2.+sin(r*40.+a*5.)*.22,.25+.6*smoothstep(pu,.30,r)*(.6+.6*vn(vec2(a*6.,r*14.))));t=1.-fib;t*=1.-smoothstep(.295,.315,r);}
   if(length(q-vec2(-.11,.13))<.055||length(q-vec2(.10,-.12))<.022)t=1.;if(som<.5)t*=som*1.6;}
  else{float to=1.05-.55*p.x*p.x-.65*(1.-som);t=1.-raya(p.y*26.+p.x*p.x*3.,to);if(p.x<-.80&&length((p-vec2(-.90,-.02))*vec2(1.,1.6))<.10)t=1.-raya(p.x*40.,.45);}
  return 1.-t;}
 float d=p.y>0.?p.y-max(up,0.):lo-p.y;d=max(d,abs(p.x)-1.);float linea=1.-smoothstep(.020,.030,abs(p.y>0.?p.y-up:(p.y-lo)*1.7)+step(1.03,abs(p.x)));float to=.93-.5*exp(-d*7.);
 float pl=.62*(1.-p.x*p.x*.72)+.10;if(p.y>0.){float c=abs(p.y-pl*(.75+.25*ab)-.02);to-=.8*exp(-c*c*900.);}float f=(p.y>0.?p.y-up*.8:p.y-lo*.8)*21.+p.x*p.x*2.;float tin=raya(f,to);if(to<.55)tin=max(tin,raya(p.x*19.-p.y*13.,to+.32));
 // pestañas
 if(p.y>0.&&abs(p.x)<1.12){float n=22.,s=(p.x+1.1)*n/2.2;for(int i=-3;i<=3;i++){float k=floor(s)+float(i)+.5,x0=(k/n)*2.2-1.1;if(abs(x0)>1.)continue;float y0=.50*ab*(1.-x0*x0)*(1.+.18*x0),l=.20+.10*h11(k),h=(p.y-y0)/l;if(h<0.||h>1.)continue;float cx=x0+(x0*.30+.03)*h*(1.1+h);tin=max(tin,1.-smoothstep(.016*(1.-h),.016*(1.-h)+.008,abs(p.x-cx)));}}
 // ceja
 vec2 c=p-vec2(.0,.93+.12*ab);float arco=c.y+.22*c.x*c.x-.10*c.x;float gr=.115*(1.-pow(abs(c.x*.82),3.));if(abs(arco)<gr&&abs(c.x)<1.15)tin=max(tin,raya(c.x*17.-c.y*11.+vn(c*9.)*.6,.18+.6*smoothstep(.2,1.,abs(arco)/gr)));
 return clamp(max(tin,linea),0.,1.);}
float labios(vec2 p,float ab,out float dentro){float x=p.x;float s=1.-x*x;float arr=.40*pow(max(s,0.),.75)*(1.-.30*exp(-x*x*32.))+.02,aba=-.48*pow(max(s,0.),.62),mi=.045*cos(x*4.2)*s;float g2=.13*ab*s;dentro=step(abs(x),1.)*step(aba,p.y)*step(p.y,arr);if(dentro<.5){float d=max(max(p.y-arr,aba-p.y),0.)+max(abs(x)-1.,0.);return raya((p.y+x*x*.2)*19.,.985-.42*exp(-d*9.));}
 if(p.y<mi+g2*.5&&p.y>mi-g2*.5-.012){float di=step(mi+g2*.05,p.y);return di>.5&&g2>.03?raya(x*8.,.96):1.;}float u=p.y>mi?(p.y-mi)/(arr-mi):(mi-p.y)/(mi-aba);float to=p.y>mi?.30+.42*u:.42+.55*sin(u*2.7)-.12*u;to+=.22*(vn(vec2(x*24.,u*2.))-.5);if(p.y<mi)to+=.45*exp(-pow((u-.42)*4.5,2.)-pow((x+.18)*3.4,2.));
 return raya(x*34.+ (p.y>mi?1.:-1.)*x*u*9.+vn(p*7.)*.5,to);}
float villa(vec2 p,out float dentro){float c=floor(p.x*7.),f=fract(p.x*7.),h=.14+.42*h11(c)*exp(-pow((c-1.)/9.,2.))+.10*h11(c+4.);if(h11(c+9.)>.72&&abs(f-.5)<.03)h+=.12;dentro=step(p.y,h)*step(-.42,p.y);if(dentro<.5){return raya(p.y*30.+vn(p*vec2(2.,5.))*1.4,.80+.2*p.y+.2*fbm(p*2.));}
 if(p.y<0.)return raya(p.y*34.+sin(p.x*9.+p.y*30.)*.5,.42+.4*vn(vec2(p.x*7.,p.y*22.)));vec2 v=vec2(f*4.,p.y*30.),i=floor(v),w=fract(v);if(w.x>.25&&w.x<.8&&w.y>.25&&w.y<.8&&h21(i+c*7.)>.5)return 0.;return raya(p.x*70.,f<.4?.55:.18);}
void main(){vec2 px=gl_FragCoord.xy,p=(px*2.-R)/R.y;float sem=uP;vec3 papel=cP*(.93+.09*fbm(p*3.)+.05*(vn(px*.9)-.5));vec3 col=papel;float d_;
 // fondo de color con trama de puntos
 vec2 gp=mat2(.866,.5,-.5,.866)*px/11.;vec2 q=fract(gp)-.5;
 if(uModo<.5){float a=atan(p.y+.05,p.x-.35),r=length(p-vec2(.35,-.05));float ray=step(.5,fract(a/6.2832*26.+sem*.04));vec3 f=mix(cG,cP,ray*smoothstep(.1,.5,uAbre));float som=smoothstep(.2,2.,r);f=mix(f,cT,step(length(q),.62*som*.55));col=f*(.94+.08*fbm(p*4.));}
 else if(uModo<1.5){float som=.15+.5*smoothstep(1.,-1.,p.y);col=mix(cF,cT,step(length(q),som*.6))*(.94+.08*fbm(p*4.));}
 else{float som=.10+.75*smoothstep(-.9,1.1,p.y)*(1.-uFlash);col=mix(cP,cT,step(length(q),som*.72))*(.95+.08*fbm(p*4.));}
 // recorte
 vec2 c=vec2(0);float esc=1.,den,tin,forma;
 if(uModo<.5){c=vec2(.46,-.17);esc=1.0+uK*.10;vec2 o=(p-c)/esc;forma=length(o*vec2(.86,1.28)-vec2(0,.16))-1.02;tin=ojo(o,uMira,uAbre,uFlash,den);
  // lágrimas
  for(int i=0;i<3;i++){float f=float(i),v=fract(sem*.045+f*.37);vec2 l=o-vec2(-.42+f*.40,-.30-.1*f*(2.-f)-v*v*1.1);float s=.085*(.6+.4*min(v*6.,1.));vec2 m=l/s;float g=length(vec2(m.x*(1.+max(m.y,0.)*.9),m.y*(m.y>0.?.55:1.)))-1.;if(g<0.){tin=max(1.-smoothstep(-.10,-.16,g),raya(l.x*60.,.55+.6*m.x));if(length(m-vec2(-.3,-.2))<.2)tin=0.;den=1.;}}
 }else if(uModo<1.5){float corta=.34*smoothstep(.45,1.,uK);float lado=step(p.x+p.y*.25+rasga(p.yy,3.)*1.5,.12)*2.-1.;c=vec2(.10-lado*corta,-.42+lado*corta*.12);esc=.86;vec2 o=(p-c)/esc;forma=max(length(o*vec2(.84,1.36))-1.05,lado>0.?(p.x+p.y*.25+rasga(p.yy,3.)*1.5-.12+corta):-(p.x+p.y*.25+rasga(p.yy,3.)*1.5-.12-corta));if(corta>.001&&abs(p.x+p.y*.25-.12)<corta)forma=1.;tin=labios(o,.35+.8*uFlash,den);
 }else{float l=sign(p.x);c=vec2(l*.88,-.33);esc=.70;vec2 o=(p-c)/esc;o.x*=l;forma=length(o*vec2(.86,1.32)-vec2(0,.12))-1.0;tin=ojo(o,vec2(uMira.x*l,uMira.y),uAbre,uFlash,den);}
 // postal de la ciudad detrás
 if(uModo>.5){vec2 o=uModo<1.5?(p-vec2(.15,.02))/1.05:(p-vec2(0,-.86))/1.;float an=uModo<1.5?1.45:2.2;float borde=max(abs(o.x)-an,uModo<1.5?abs(o.y-.0)-.66:abs(o.y)-.62)+rasga(o,7.);float dv;if(borde<.0){float ti=villa(o*vec2(1.,1.)+vec2(0,.12),dv);col=borde>-.022?cP*1.05:mix(papel,cT,ti*.92);if(uModo<1.5&&borde<-.022)col=mix(col,col*mix(cF,vec3(1),.35)*1.4,.55);}else col*=1.-.45*exp(-borde*22.);}
 float bo=forma+rasga(p-c,1.);if(bo<0.){vec2 cor=vec2(.012,-.010);float dn=den;vec3 k=papel;
  if(uModo>.5&&uModo<1.5){float x_;labios((p-c+cor)/esc,.35+.8*uFlash,x_);k=mix(papel,cG,x_*.92);}else{vec2 o=(p-c+cor)/esc;if(uModo>1.5)o.x*=sign(p.x);float r=length(o-(uModo>1.5?vec2(uMira.x*sign(p.x),uMira.y):uMira));float x_;ojo(o,vec2(0),uAbre,0.,x_);if(r<.33&&x_>.5)k=mix(papel,uModo>1.5?cG:cF,.85);}
  col=mix(k,cT,clamp(tin,0.,1.)*.96);if(bo>-.02)col=cP*1.06;}else col*=1.-.55*exp(-bo*16.);
 O=vec4(col,1);}`;
const MG = motor(PG), encima = lienzo(), LETRAS = ["400 200px 'Archivo Black'", "400 200px 'League Gothic'", "900 200px 'Playfair Display'", "700 200px Oswald"];
function papelito(c, x, y, w, h, n, tono) { c.beginPath(); const p = []; for (let i = 0; i <= 14; i++) p.push([x + w * i / 14, y + (rnd(n + i) - .5) * 13]); for (let i = 0; i <= 5; i++) p.push([x + w + (rnd(n + i + 30) - .5) * 13, y + h * i / 5]); for (let i = 14; i >= 0; i--) p.push([x + w * i / 14, y + h + (rnd(n + i + 60) - .5) * 13]); for (let i = 5; i >= 0; i--) p.push([x + (rnd(n + i + 90) - .5) * 13, y + h * i / 5]); p.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.closePath(); c.fillStyle = tono; c.fill(); }
// Palabras recortadas de revistas distintas, dentro de la caja [x, y, ancho, alto].
function recortes(t, f, [X, Y, AN, AL]) {
  const filas = renglones(f.w), semilla = Math.round(f.w[0][1] * 7), medidas = []; let i = 0;
  for (const r of filas) { const fila = []; for (const w of r) { const n = semilla + i * 13, tipo = LETRAS[Math.floor(rnd(n) * 4)], may = rnd(n + 1) > .3 || w[3], s = may ? limpia(w[0]).toUpperCase() : limpia(w[0]).toLowerCase(); g.font = tipo; const m = g.measureText(s); fila.push({ w, s, tipo, n, an: (m.width + 70) * (tipo.includes("Gothic") ? 1.25 : 1), i: i++ }); } medidas.push(fila); }
  const alto = 236, esc = min(AN / max(...medidas.map(r => r.reduce((a, q) => a + q.an - 8, 0))), AL / (alto * filas.length), 1.25);
  medidas.forEach((r, k) => { let x = X + (AN - r.reduce((a, q) => a + q.an - 8, 0) * esc) / 2; const y = Y + (AL - alto * filas.length * esc) / 2 + k * alto * esc;
    for (const q of r) { const d = t - q.w[1], ww = q.an * esc; if (d > -.05) { const golpe = d < .04 ? 1.55 : d < .12 ? 1.12 : 1, tw = Math.floor(t * 4 + rnd(q.n) * 4), clase = q.w[3] ? 2 : Math.floor(rnd(q.n + 5) * 2);
        g.save(); g.translate(x + ww / 2, y + alto * esc / 2 + (rnd(q.n + 3) - .5) * 26); g.rotate((rnd(q.n + 2) - .5) * .13 + (rnd(tw + q.n) - .5) * .012); g.scale(esc * golpe, esc * golpe); g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = 14; g.shadowOffsetX = 7; g.shadowOffsetY = 9;
        papelito(g, -q.an / 2 + 6, -108, q.an - 12, 212, q.n, [PAPEL.papel, PAPEL.tinta, PAPEL.golpe][clase]); g.shadowColor = "transparent"; g.fillStyle = [PAPEL.tinta, PAPEL.papel, PAPEL.papel][clase]; g.font = q.tipo; g.textAlign = "center"; g.textBaseline = "alphabetic"; if (q.tipo.includes("Gothic")) g.scale(1.25, 1.12); if (/[ÁÉÍÓÚÑÜ]/.test(q.s)) { g.translate(0, 14); g.scale(1, .84); } g.fillText(q.s, 0, 72); g.restore(); }
      x += ww - 8 * esc; } }); }
const LAMINA = { ojo: 0, labios: 1, rayos: 2 }, SITIO = { ojo: [W * .03, H * .05, W * .62, H * .42], labios: [W * .05, H * .04, W * .90, H * .46], rayos: [W * .07, H * .03, W * .86, H * .43] };
function dibuja(t0) {
  const t = Math.floor(t0 * 12 + .001) / 12, o = toma(t0), n = o.escena, k = avance(t0, o), f = frase(t0); escucha(t0); if (!(n in LAMINA)) throw new Error(`Grabado no tiene la escena ${n}`);
  const golpes = (o.rayos || []).map(r => Array.isArray(r) ? r[0] : r), ult = golpes.filter(a => t0 >= a).at(-1), d = ult === undefined ? 9 : t0 - ult, fl = Math.exp(-d * 4), parpado = ramp(t, o.a, o.a + .35) * (1 - hump(t % 3.7, 3.3, 3.42, 3.46, 3.6));
  MG.pasa("lamina", null, { T: t, uModo: LAMINA[n], uP: t * 12, uK: k, uFlash: max(fl, n === "labios" ? nivel(VOZ, t0) : banda(MIX, t0, 1) * .8), uAbre: max(.06, parpado), uMira: [sin(t * .9) * .14, .06 + cos(t * 1.3) * .05], cP: uno(PAPEL.papel), cT: uno(PAPEL.tinta), cG: uno(PAPEL.golpe), cF: uno(PAPEL.frio) });
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.drawImage(MG.canvas, 0, 0);
  if (n === "rayos" && d < 1.5) for (const l of [-1, 1]) { const x0 = W / 2 + l * H * .44, y0 = H * .64, van = clamp(d / .12) * 8; for (const [an, c] of [[62, PAPEL.tinta], [44, PAPEL.papel], [30, PAPEL.golpe]]) { g.strokeStyle = c; g.lineWidth = an; g.lineJoin = "miter"; g.miterLimit = 4; g.beginPath(); g.moveTo(x0, y0); for (let i = 1; i <= van; i++) g.lineTo(x0 - l * i * W * .035 , y0 + i * H * .034 + (i % 2 ? -1 : 1) * 46); g.stroke(); } }
  if (f) recortes(t, f, o.sitio || SITIO[n]);
  g.save(); g.globalCompositeOperation = "multiply"; g.globalAlpha = .5; grano(); g.restore();
}
