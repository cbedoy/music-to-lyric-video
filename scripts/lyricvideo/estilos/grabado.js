// Grabado y collage: tinta en papel, dos colores corridos y palabras recortadas. Se mueve a saltos, 12 veces por segundo. Láminas: ojo, labios, rayos, pulmones, mano, polilla, rio, cabeza, rosas, luna, reloj, ciudad, vortice.
const PAPEL = { papel: "#e9dfc8", tinta: "#17130f", golpe: "#d8321f", frio: "#2f6f86", ...(typeof COLORES === "undefined" ? {} : COLORES) };
const uno = c => hex(c).map(v => v / 255), PG = {};
const TINTAS = GLSL + `uniform float uModo, uP, uK, uFlash, uAbre; uniform vec2 uMira; uniform vec3 cP, cT, cG, cF; uniform vec3 uCam; uniform float uFondo, uAire;
float raya(float fase,float tono){float w=fract(fase)-.5;float an=clamp(1.-tono,0.,1.)*.5;float aa=clamp(fwidth(fase)*.9,.02,.5);return 1.-smoothstep(an-aa,an+aa,abs(w));}
float rasga(vec2 p,float s){return (fbm(p*5.+s)-.5)*.085+(vn(p*46.+s)-.5)*.013;}
float ojo(vec2 p,vec2 mira,float ab,float pul,out float dentro){                         // tinta de un ojo de ancho 2
 float up=.50*ab*(1.-p.x*p.x)*(1.+.18*p.x),lo=-.36*(1.-p.x*p.x)*(1.-.1*p.x);dentro=step(abs(p.x),1.)*step(lo,p.y)*step(p.y,up);float t;
 if(dentro>.5){vec2 q=p-mira;float r=length(q),a=atan(q.y,q.x);float som=smoothstep(.0,.22,up-p.y);
  if(r<.33){float pu=.12+.07*pul;if(r<pu)t=0.;else{float fib=raya(a*26./6.2832*2.+sin(r*40.+a*5.)*.22,.25+.6*smoothstep(pu,.30,r)*(.6+.6*vn(vec2(a*6.,r*14.))));t=1.-fib;t*=1.-smoothstep(.295,.315,r);}
   if(length(q-vec2(-.11,.13))<.055||length(q-vec2(.10,-.12))<.022)t=1.;if(som<.5)t*=som*1.6;}
  else{float to=1.05-.55*p.x*p.x-.65*(1.-som);t=1.-raya(p.y*26.+p.x*p.x*3.,to);if(p.x<-.80&&length((p-vec2(-.90,-.02))*vec2(1.,1.6))<.10)t=1.-raya(p.x*40.,.45);}
  return 1.-t;}
 bool arr=p.y>(ab<0.?max(up,lo):0.);float d=arr?p.y-(ab<0.?up:max(up,0.)):lo-p.y;d=max(d,abs(p.x)-1.);float linea=1.-smoothstep(.020,.030,abs(arr?p.y-up:(p.y-lo)*1.7)+step(1.03,abs(p.x)));float to=.93-.5*exp(-d*7.);
 float pl=.62*(1.-p.x*p.x*.72)+.10;if(arr){float c=abs(p.y-pl*(.75+.25*ab)-.02);to-=.8*exp(-c*c*900.);}float f=(arr?p.y-up*.8:p.y-lo*.8)*21.+p.x*p.x*2.;float tin=raya(f,to);if(to<.55)tin=max(tin,raya(p.x*19.-p.y*13.,to+.32));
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
`;
PG.lamina = TINTAS + `void main(){vec2 px=gl_FragCoord.xy,p=(px*2.-R)/R.y/uCam.z+uCam.xy;float sem=uP;vec3 papel=cP*(.93+.09*fbm(p*3.)+.05*(vn(px*.9)-.5));vec3 col=papel;float d_;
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
// Las demás láminas: pieza() da el recorte (forma < 0 es papel), la tinta (0 a 1) y la mancha de color, que se imprime corrida.
const UTIL = `
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float cap(vec2 p,vec2 a,vec2 b,float ra,float rb,out vec2 q){vec2 d=b-a;float h=clamp(dot(p-a,d)/dot(d,d),0.,1.);q=vec2(h*length(d),dot(p-a,vec2(-d.y,d.x))/length(d));return length(p-a-d*h)-mix(ra,rb,h);}
float cap(vec2 p,vec2 a,vec2 b,float ra,float rb){vec2 q;return cap(p,a,b,ra,rb,q);}
float filo(float d,float w){return 1.-smoothstep(w,w+.008,abs(d));}
float iris(vec2 q,float r0,float pul){float r=length(q)/r0,a=atan(q.y,q.x);if(r>1.)return 0.;if(r<.36+.2*pul)return length(q/r0-vec2(-.18,.2))<.13?0.:1.;return max(raya(a*8.3+sin(r*13.+a*5.)*.22,.25+.6*smoothstep(.4,.9,r)),smoothstep(.88,.94,r));}
float humo(vec2 p,float s){vec2 w=vec2(fbm(p*1.6+vec2(s,-T*.35)),fbm(p*1.6+vec2(4.,s-T*.3)));return fbm(p*1.3+w*2.4+vec2(0,-T*.25));}
`;
const IMPRIME = `
void main(){vec2 px=gl_FragCoord.xy,p=(px*2.-R)/R.y/uCam.z+uCam.xy;vec3 papel=cP*(.93+.09*fbm(p*3.)+.05*(vn(px*.9)-.5)),col;
 vec2 q=fract(mat2(.866,.5,-.5,.866)*px/11.)-.5;float grano=.94+.08*fbm(p*4.);
 if(uFondo<.5){float a=atan(p.y+.05,p.x),r=length(p);float ray=step(.5,fract(a/6.2832*26.+uP*.04));col=mix(cG,cP,ray);col=mix(col,cT,step(length(q),.36*smoothstep(.2,2.,r)));}
 else if(uFondo<1.5)col=mix(cF,cT,step(length(q),(.15+.5*smoothstep(1.,-1.,p.y))*.6));
 else if(uFondo<2.5)col=mix(cP,cT,step(length(q),(.10+.75*smoothstep(-.9,1.1,p.y))*(1.-uFlash)*.72));
 else if(uFondo<3.5)col=mix(cG,cT,step(length(q),(.08+.5*length(p*.6))*.62));
 else col=mix(cT,cP,step(length(q),.16+.10*sin(p.x*2.+p.y*3.)));
 col*=grano;float f,t,m,f2,t2,m2;vec3 cm,c2;pieza(p,f,t,m,cm);pieza(p+vec2(.012,-.010),f2,t2,m2,c2);
 float bo=f+(f>-5.?rasga(p,1.):0.);if(bo<0.){col=mix(mix(papel,c2,clamp(m2,0.,1.)*.92),cT,clamp(t,0.,1.)*.96);if(bo>-.02)col=cP*1.06;}else col*=1.-.55*exp(-bo*16.);
 O=vec4(col,1);}`;
const LAMINAS = {
  pulmones: { fondo: 0, sitio: [.03, .10, .47, .62], cam: [-.62, 0, .92], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){vec2 o=p/(1.+.06*uAire);float s=abs(o.x);vec2 l=vec2((s-.44)*mix(1.45,2.25,smoothstep(-.6,.75,o.y))+.10*o.y,(o.y+.06)*.92);float d=(length(l)-.60)*.62;d=max(d,.20-length((o-vec2(.06,-.34))*vec2(1.,.8)));
 vec2 q;float tr=cap(o,vec2(0,${H > W ? "3.2" : "1.02"}),vec2(0,.36),.085,.075,q),br=cap(vec2(s,o.y),vec2(0,.38),vec2(.30,.08),.07,.05);float an=min(tr,br);t=0.;m=0.;cm=cG;forma=min(d,an)-.13;
 if(d<0.){float pr=clamp(-d/.24,0.,1.);t=raya(o.y*24.+l.x*l.x*5.+fbm(o*4.)*.8,.38+.60*pr-.25*smoothstep(.0,.5,l.x));vec2 b=vec2(s-.27,o.y-.09);float ar=9.;float g=.036;b=rot(-1.05)*b;for(int i=0;i<6;i++){float L=.24*pow(.76,float(i));ar=min(ar,length(vec2(b.x,b.y+0.-clamp(b.y,0.,L)))-g*(1.-.4*clamp(b.y/L,0.,1.)));b.y-=L;b.x=abs(b.x);b=rot(.52)*b;g*=.72;}
  t=mix(t,0.,1.-smoothstep(.010,.018,ar));t=max(t,1.-smoothstep(-.004,.004,ar));float nivel=-.72+1.45*uK;float hu=humo(o*1.6,2.);m=step(o.y+(hu-.5)*.6,nivel);if(m>.5)t=max(t*.75,raya(hu*13.,.72));t=max(t,filo(d,.010));}
 else if(an<0.){t=o.y>.36?raya(o.y*15.+q.y*q.y*18.,.52-.4*smoothstep(.0,.08,q.y)):raya(o.y*30.,.45);t=max(t,filo(an,.009));}
 else{t=max(filo(d,.012),filo(an,.012));t=max(t,raya(o.y*17.+s*s*2.,.985-.35*exp(-min(d,an)*12.)));}}` },
  mano: { fondo: 1, sitio: [.03, .07, .50, .60], cam: [-.72, .02, 1], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){vec2 o=rot(.10+.03*sin(T*1.1))*(p-vec2(.02,-.12));o/=.98;float d=9.,di;vec2 q,z=vec2(0);float ra=.07;vec2 g;float mu=sin(T*1.7)*.02;t=0.;m=0.;cm=cF;
 for(int i=0;i<4;i++){float f=float(i),x=-.225+f*.148,L=i==0?.40:i==1?.54:i==2?.56:.47;vec2 a=vec2(x,-.14-.03*abs(f-1.8)),b=a+vec2((f-1.6)*.075+mu*(f-1.),L);di=cap(o,a,b,.078,.052,g);if(di<d){d=di;z=g;ra=.066;}}
 di=cap(o,vec2(-.16,-.52),vec2(-.50,-.16),.095,.055,g);if(di<d){d=di;z=g;ra=.075;}
 vec2 c=abs(o-vec2(0,-.40))-vec2(.215,.25)+.11;float pa=length(max(c,0.))+min(max(c.x,c.y),0.)-.11;float mu2=cap(o,vec2(0,-.6),vec2(.03,-1.9),.165,.21,g);float cu=min(pa,mu2);float k=max(.07-abs(cu-d),0.)/.07;float un=min(cu,d)-k*k*.0175;bool dedo=d<cu;
 float hm=humo(vec2(p.x*1.25,p.y)*1.2,1.),col_=abs(p.x-.12*sin(p.y*3.-T)-.05)-.34-.42*smoothstep(-.4,1.1,p.y);float hd=col_+(hm-.5)*.75;forma=min(un,max(hd,-p.y-.55))-.09;
 if(un<0.){float pr=clamp(-un/(dedo?ra:.17),0.,1.);float to=.40+.58*sqrt(pr)-.30*smoothstep(-.02,.10,dedo?-z.y:o.x-.02);t=dedo?raya(z.x*42.+z.y*z.y*90.,to):raya(o.y*34.+o.x*o.x*22.,to);if(dedo){t=max(t,filo(z.x-.19-.01*cos(z.y*50.),.004)*step(abs(z.y),.05));}else{t=max(t,filo(length((o-vec2(-.24,-.52))*vec2(1.,.8))-.23,.005)*step(-.22,o.x)*step(o.y,-.28));t=max(t,filo(o.y+.30+.35*o.x*o.x-.10*o.x,.005)*step(abs(o.x-.03),.17));t=max(t,filo(o.y+.40+.28*o.x,.005)*step(abs(o.x),.15));}t=max(t,filo(un,.011));}
 else{float dentro=step(hd,0.);t=dentro*raya(hm*15.,.50+.35*smoothstep(-.35,.0,hd));m=dentro*.85;t=max(t,filo(un,.010));t=max(t,(1.-dentro)*raya(p.y*17.,.97));}}` },
  polilla: { fondo: 3, sitio: [.05, .62, .60, .33], cam: [0, -.20, .92], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){float al=.80+.20*cos(T*(5.+6.*uFlash));vec2 o=p;float s=abs(o.x)/al;t=0.;m=0.;cm=cG;vec2 h=vec2(s,o.y);
 vec2 a=rot(-.42)*(h-vec2(.60,.26));float an=atan(a.y*1.7,a.x);float d1=(length(a*vec2(1.,1.72+.5*a.x))-.62-.018*cos(an*17.))*.62;vec2 b=rot(.70)*(h-vec2(.42,-.33));float bn=atan(b.y*1.4,b.x);float d2=(length(b*vec2(1.,1.35))-.42-.020*cos(bn*13.))*.72;
 vec2 q;float cu=cap(o,vec2(0,.24),vec2(0,-.50),.098,.035,q),ca=length((o-vec2(0,.36))*vec2(1.,1.1))-.085;float cuerpo=min(cu,ca);vec2 e=vec2(abs(o.x),o.y)-vec2(.04,.42);float cx=.42*e.y+.55*e.y*e.y;float ant=max(abs(e.x-cx)-.007,max(-e.y,e.y-.42));float pe=max(abs(e.x-cx)-.075*(1.-e.y*1.6),max(-e.y,e.y-.42));forma=min(min(d1,d2),min(cuerpo,max(pe,0.)))-.085;
 float v=atan(h.y-.08,h.x+.03),rr=length(h-vec2(0,.08));vec2 c1=h-vec2(.70,.34),c2=h-vec2(.46,-.36);
 if(cuerpo<0.){t=raya(o.y*24.-o.x*o.x*40.,.42+.4*smoothstep(.09,.0,abs(o.x))-.3*step(0.,o.x));t=max(t,filo(cuerpo,.010));}
 else if(d1<0.){float ban=.5+.5*sin(rr*21.+sin(v*9.)*.7);t=raya(v*27.,.22+.72*ban*smoothstep(0.,.10,-d1));t=max(t,filo(d1,.012));t=max(t,filo(d1+.05,.006));float r=length(c1);if(r<.185){m=step(r,.165);t=r<.165?iris(c1,.150,uFlash):1.;}}
 else if(d2<0.){float ban=.5+.5*sin(rr*25.+2.);t=raya(v*23.+rr*3.,.30+.62*ban*smoothstep(0.,.10,-d2));t=max(t,filo(d2,.012));float r=length(c2);if(r<.135){m=step(r,.12);t=r<.12?iris(c2,.105,uFlash):1.;}}
 t=max(t,1.-smoothstep(0.,.006,ant));if(pe<0.)t=max(t,raya(e.y*38.-abs(e.x-cx)*20.,.55));}` },
  rio: { fondo: 1, sitio: [.05, .05, .90, .34], cam: [0, 0, 1], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){vec2 e=(p-vec2(0,-.02))/.62;float de,x_;t=ojo(e,uMira,uAbre,uFlash,de);forma=length(e*vec2(.84,1.30)-vec2(0,.12))*.62-.66;m=step(length(e-uMira),.33)*de;cm=cF;
 for(int i=0;i<2;i++){float c=(i==0?-.27:.27)+.03*sin(p.y*7.-T*3.+float(i)*2.),w=.045+.13*smoothstep(-.15,-1.,p.y);float lo=-.02-.36*.62*(1.-c*c/.38);if(p.y<lo+.01&&abs(p.x-c)<w){float u=(p.x-c)/w;t=max(raya(p.x*46./(1.+w*4.)+sin(p.y*9.-T*4.)*.35,.62+.3*u),step(.90,abs(u)));m=1.;cm=cF;forma=-1.;}}
 float agua=-.98+.52*uK;for(int i=0;i<5;i++){float f=float(i),cr=agua+.30-f*.17+.055*sin(p.x*(2.6+f*.5)+T*(1.3+f*.3)+f*2.)+.028*sin(p.x*7.+f*4.-T*2.);
  if(i==2){vec2 b=p-vec2(-.95+.30*uK,cr+.10);b=rot(.12*sin(T*1.6))*b;float ca=max(abs(b.x)-.20-b.y*.9,max(-b.y-.07,b.y-.02)),ve=max(b.y-.24+abs(b.x)*1.6,-b.y+.02);float ba=min(ca,ve);if(ba<.012){forma=-1.;m=0.;t=ba>-.006?1.:ve<0.?raya(b.x*50.,b.x>0.?.45:.95):raya(b.y*60.,.7);}}
  if(p.y<cr){float u=cr-p.y;t=raya(u*27.+sin(p.x*5.+f*3.)*.5,.36+.55*smoothstep(.14,.0,u)+.12*sin(p.x*4.+f));if(u<.012)t=1.;else if(u<.034)t=0.;m=1.;cm=mod(f,2.)<.5?cF:mix(cF,cP,.35);forma=-1.;}}}` },
  cabeza: { fondo: 2, sitio: [.52, .10, .45, .66], cam: [.70, -.05, .98], glsl: `const vec2 V[24]=vec2[24](vec2(-.44,-1.6),vec2(-.40,-.66),vec2(-.62,-.28),vec2(-.69,.12),vec2(-.56,.52),vec2(-.24,.77),vec2(.12,.77),vec2(.38,.57),vec2(.475,.28),vec2(.445,.13),vec2(.52,.00),vec2(.625,-.155),vec2(.575,-.215),vec2(.475,-.225),vec2(.475,-.285),vec2(.545,-.335),vec2(.485,-.39),vec2(.53,-.445),vec2(.455,-.51),vec2(.49,-.61),vec2(.41,-.725),vec2(.13,-.70),vec2(.05,-.84),vec2(.14,-1.6));
 float poli(vec2 p){float d=9.,s=1.;for(int i=0,j=23;i<24;j=i,i++){vec2 e=V[j]-V[i],w=p-V[i],b=w-e*clamp(dot(w,e)/dot(e,e),0.,1.);d=min(d,dot(b,b));bvec3 c=bvec3(p.y>=V[i].y,p.y<V[j].y,e.x*w.y>e.y*w.x);if(all(c)||all(not(c)))s=-s;}return s*sqrt(d)-.022;}
 void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){float d=poli(p);forma=d-.10;m=0.;cm=cG;t=0.;vec2 c=p-vec2(-.10,.25);float v=length(c*vec2(.86,1.06))-.40;
 if(d<0.){t=raya(d*30.+p.x*4.+fbm(p*3.)*.5,.26+.74*smoothstep(.0,.30,-d)-.30*smoothstep(-.1,-.7,p.x));vec2 e=p-vec2(.335,.035);float oj=max(abs(e.y+.10*e.x)-.032*(1.-pow(abs(e.x-.02)*11.,2.)),abs(e.x-.02)-.09);if(length(e*vec2(1.,1.3))<.13)t=raya(p.y*42.,.88);if(oj<0.)t=1.;t=max(t,filo(e.y-.115+.7*pow(e.x+.02,2.),.013)*step(abs(e.x),.13));t=max(t,filo(p.y+.392,.006)*step(.40,p.x));vec2 k=p-vec2(-.16,-.17);if(length(k*vec2(1.5,1.))<.13){t=raya(length(k*vec2(1.5,1.))*38.,.6);}
  t=max(t,filo(d,.012));if(v<.0){float r=length(c),a=atan(c.y,c.x);m=1.;cm=cG;t=raya(r*17.-a*2./6.2832*1.-T*.9,.58);if(r<.125){m=1.;cm=cP;t=iris(c,.115,uFlash);}if(v>-.022)t=0.;}else if(v<.012)t=1.;}
 else t=max(filo(d,.012),raya(p.y*17.,.985-.4*exp(-d*12.)));}` },
  rosas: { fondo: 3, sitio: [.05, .04, .90, .34], cam: [0, .12, 1], glsl: `float rosa(vec2 p,float s,out float den){float r=length(p),a=atan(p.y,p.x),t=0.;den=0.;for(int i=0;i<7;i++){float f=float(i),R_=.56*pow(.76,f),n=i<3?5.:3.;float g=a+f*1.9+s+.05*sin(T+f);float b=R_*(.80+.20*pow(abs(cos(g*n*.5)),.55));if(r<b){den=1.;float u=r/b;float dent=pow(abs(cos(g*n*.5)),.5);t=raya(a*(i<3?23.:14.)+u*1.6*sin(g*n),.12+.82*smoothstep(.62,.95,u)*(.5+.5*dent));t=max(t,1.-smoothstep(.010,.018,b-r));if(dent<.18&&u>.7)t=1.;}}if(r<.05)t=1.;return t;}
 void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){float x=.66-.40*uK;t=0.;m=0.;forma=9.;cm=cP;
 for(int i=0;i<2;i++){float l=i==0?-1.:1.;vec2 q;vec2 c=vec2(l*x,-.16+.02*sin(T*1.2+l));float ta=cap(p,c,vec2(l*(x+.22),${H > W ? "-3.0" : "-1.5"}),.028,.034,q);vec2 h=rot(l*.75)*(p-vec2(l*(x+.24),-.78));float ho=(length(h*vec2(1.,2.3+h.x*l*1.6))-.27)*.5;if(ho<0.){t=raya((h.x*l+abs(h.y)*1.1)*28.,.45+.3*step(0.,h.y));t=max(t,max(filo(ho,.007),filo(h.y,.005)));m=0.;}if(ta<0.){t=raya(q.x*30.,.35);}forma=min(forma,min(ta,ho)-.05);}
 for(int i=0;i<2;i++){float l=i==0?1.:-1.;vec2 c=vec2(l*x,-.16+.02*sin(T*1.2+l));float de;float k=rosa(rot(l*.08*sin(T*.8))*(p-c),l*2.,de);forma=min(forma,length(p-c)-.60);if(de>.5){float me=smoothstep(.55,1.,uK)*step(.5,fract((p.x+p.y)*9.));t=k;m=1.;cm=l>0.?mix(cF,cG,me):mix(cG*1.,cF,me);}}
 if(m<.5){float hm=humo(p*vec2(1.5,.8),3.),w=abs(p.x+.10*sin(p.y*4.-T))-.26+(hm-.5)*.5;if(w<0.&&p.y>-.1){forma=min(forma,-1.);t=raya(hm*14.,.55);cm=cP;}}}` },
  luna: { fondo: 4, sitio: [.48, .08, .49, .58], cam: [.62, -.05, 1], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){forma=-9.;m=0.;cm=cP;t=raya(p.y*20.+(fbm(p*vec2(1.,2.6)+T*.05)-.5)*7.,.20+.30*fbm(p*2.+3.));vec2 id=floor(p*5.);vec2 e=fract(p*5.)-.5-(h22(id)-.5)*.6;if(h21(id+3.)>.72&&p.y>-.4){float br=.10+.05*sin(T*3.+h21(id)*9.);if(abs(e.x)*abs(e.y)<.0016&&length(e)<br*2.)t=0.;}
 vec2 c=p-vec2(0,.20);float col=floor(p.x*17.),dr=pow(h11(col+3.),2.5)*1.15*uK,ancho=.5-abs(fract(p.x*17.)-.5);float borde=sqrt(max(.60*.60-pow((col+.5)/17.,2.),0.));bool gota=abs((col+.5)/17.)<.585&&c.y<0.&&c.y>-borde-dr&&(ancho>.16||c.y>-borde);
 float r=length(c);if(r<.62||(gota&&r>=.62)){float z=sqrt(max(0.,1.-r*r/.3844));vec2 k=c;t=r<.62?raya(c.y*25.+c.x*c.x*7.*sign(c.y),.42+.62*z*smoothstep(-.75,.45,c.x+c.y*.4)):raya(p.x*51.,.62);for(int i=0;i<5;i++){vec2 q=vec2(h11(float(i)+2.)-.5,h11(float(i)+8.)-.5)*.72;float R_=.05+.075*h11(float(i)+4.),l=length((c-q)*vec2(1.,1.15));if(l<R_)t=raya(c.y*50.,.98-.75*smoothstep(-.7*R_,.9*R_,(c.x-q.x)-(c.y-q.y)));t=max(t,filo(l-R_,.006)*step(r,.6));}m=1.;cm=mix(cP,cG,.0);if(r<.62&&r>.606)t=0.;}
 else if(r<.66)t=1.;
 float ag=-.70;if(p.y<ag){float u=ag-p.y;t=raya(u*30.+sin(p.x*6.+T*2.)*.35,.22+.5*smoothstep(.62,.0,abs(p.x+.05*sin(u*40.+T*4.)))+.1*sin(p.x*9.+u*30.));if(u<.012)t=0.;}}` },
  reloj: { fondo: 0, sitio: [.03, .10, .45, .62], cam: [-.70, 0, 1], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){float r=length(p),a=atan(p.x,p.y);forma=r-.94;m=0.;cm=cF;t=0.;if(r>.80){t=raya(a*20.,.25+.65*smoothstep(.80,.86,r)*smoothstep(.93,.86,r));t=max(t,max(filo(r-.80,.012),filo(r-.90,.008)));}
 else{t=raya(r*20.,.93);float h=a/6.2832*12.,k=abs(fract(h+.5)-.5)*6.2832/12.*r;bool g=mod(floor(h+.5),3.)<.5;if(r>(g?.60:.66)&&r<.76&&k<(g?.026:.012))t=1.;float s=abs(fract(a/6.2832*60.+.5)-.5)*6.2832/60.*r;if(r>.73&&r<.76&&s<.004)t=1.;
  if(r<.335){float de;vec2 e=p/.335*1.02;t=ojo(e*vec2(1.,1.)*.98,uMira*.7,uAbre,uFlash,de);m=step(length(e-uMira*.7),.33)*de;if(r>.322)t=1.;}
  for(int i=0;i<2;i++){float v=i==0?-T*.55:-T*4.2;vec2 q=rot(v)*p;float L=i==0?.50:.70,w=i==0?.034:.022;float d=max(abs(q.x)-w*(1.-smoothstep(L*.75,L,q.y)),max(.33-q.y,q.y-L));if(d<.012){t=d<0.?1.:0.;m=0.;}}}}` },
  ciudad: { fondo: 2, sitio: [.05, .05, .90, .40], cam: [0, 0, 1], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){forma=-9.;float dv;cm=cG;vec2 s=p-vec2(.62,.12+.20*uK);float so=length(s)-.42;t=raya(p.y*22.+vn(p*vec2(1.6,4.)+T*.1)*1.8,.80+.22*p.y);m=step(so,0.);if(so<0.)t=raya(p.y*22.+vn(p*vec2(1.6,4.)+T*.1)*1.8,.93);t=max(t,filo(so,.008)*.0);
 for(int i=0;i<2;i++){float f=float(i),z=i==0?.62:1.15;vec2 o=vec2((p.x+uK*(.10+.16*f))/z+f*3.3+9.,(p.y+.36+.34*f)/z);float n=5.,c=floor(o.x*n),g=fract(o.x*n);float h=(i==0?.36:.12)+(i==0?.62:.40)*pow(h11(c+f*31.),1.6);bool pico=h11(c+5.)>.62;if(pico)h+=.16*step(abs(g-.5),.26);if(pico&&h11(c+7.)>.5&&abs(g-.5)<.022)h+=.20;
  if(o.y<h){m=0.;vec2 v=vec2(g*(4.+floor(h11(c)*3.)),o.y*21.),w=fract(v);bool ven=w.x>.24&&w.x<.80&&w.y>.22&&w.y<.80;float pr=h21(floor(v)+c*7.+floor(T*.7+h21(floor(v))*5.)*.13);t=i==0?raya(p.x*48.,g<.42?.66:.34):raya(p.x*64.,g<.42?.36:.10);if(ven&&pr>.46){t=0.;m=pr>.93?1.:0.;}if(h-o.y<.012||g<.02)t=1.;}}
 float vy=-.50;vec2 q=vec2(p.x,p.y-vy);if(q.y<.0&&q.y>-.055){t=q.y>-.012||q.y<-.043?1.:raya((q.x+q.y)*16.,.55);m=0.;}else if(q.y<=-.055){float c=fract(q.x*1.25+uK*.4)-.5;if(abs(c)<.035){t=raya(q.x*70.,.25);m=0.;}else if(q.y>-.16&&abs(abs(c)-.035-(q.y+.16)*.55)<.018){t=1.;m=0.;}}
 float x=p.x+3.6-mod(T*1.05,7.2);if(q.y>.012&&q.y<.215&&x>-1.9&&x<1.9){float v=fract(x/.76+.5);float bx=max(abs(v-.5)*.76-.365,abs(q.y-.114)-.098);if(bx<0.){m=1.;t=raya(q.y*60.,.72);float w=fract(v*6.);if(q.y>.09&&q.y<.17&&w>.16&&w<.84&&v>.05&&v<.95){m=0.;t=0.;}if(bx>-.010)t=1.;if(q.y<.045)t=max(t,raya(x*24.,.5));}}
 for(int i=0;i<3;i++){float f=float(i),z=5.+f*3.;vec2 g=p*z+vec2(sin(T*.8+f)*.4+T*.4,T*(2.2+f*.5));vec2 id=floor(g);if(h21(id+f*9.)>.62&&length(fract(g)-.5-(h22(id)-.5)*.6)<.11+.05*f){t=0.;m=0.;}}}` },
  vortice: { fondo: 4, sitio: [.08, .08, .84, .50], cam: [0, 0, 1], glsl: `void pieza(vec2 p,out float forma,out float t,out float m,out vec3 cm){forma=-9.;float r=length(p)*(1.+.03*sin(atan(p.y,p.x)*3.+T)),a=atan(p.y,p.x);float l=log(r+.02);float f=l*2.4+a/6.2832*3.-T*(.55+.5*uFlash);m=step(.5,fract(f));cm=cG;float br=fract(f*2.);t=raya(a/6.2832*150.+l*9.,m>.5?.40+.5*br:.62+.36*(1.-br));if(abs(br-.5)>.485)t=1.;float R_=.15+.10*uFlash+.75*pow(uK,5.);if(r<R_*1.9){m=1.;cm=cF;t=iris(p,R_*1.9,uFlash*.8+uK*.4);}}` } };
for (const n in LAMINAS) PG[n] = TINTAS + UTIL + LAMINAS[n].glsl + IMPRIME;
const MG = motor(PG), encima = lienzo(), LETRAS = ["400 200px 'Archivo Black'", "400 200px 'League Gothic'", "900 200px 'Playfair Display'", "700 200px Oswald"];
function papelito(c, x, y, w, h, n, tono) { c.beginPath(); const p = []; for (let i = 0; i <= 14; i++) p.push([x + w * i / 14, y + (rnd(n + i) - .5) * 13]); for (let i = 0; i <= 5; i++) p.push([x + w + (rnd(n + i + 30) - .5) * 13, y + h * i / 5]); for (let i = 14; i >= 0; i--) p.push([x + w * i / 14, y + h + (rnd(n + i + 60) - .5) * 13]); for (let i = 5; i >= 0; i--) p.push([x + (rnd(n + i + 90) - .5) * 13, y + h * i / 5]); p.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.closePath(); c.fillStyle = tono; c.fill(); }
// Palabras recortadas de revistas distintas, dentro de la caja [x, y, ancho, alto].
// Sobre el color fuerte va siempre el más claro de los dos, también en negativo.
const CLARO = () => { const l = c => uno(c).reduce((a, b) => a + b, 0); return l(PAPEL.papel) > l(PAPEL.tinta) ? PAPEL.papel : PAPEL.tinta; };
function recortes(t, f, [X, Y, AN, AL]) {
  const semilla = Math.round(f.w[0][1] * 7), alto = 236, mide = filas => { const medidas = []; let i = 0;
  for (const r of filas) { const fila = []; for (const w of r) { const n = semilla + i * 13, tipo = LETRAS[Math.floor(rnd(n) * 4)], may = rnd(n + 1) > .3 || w[3], s = may ? limpia(w[0]).toUpperCase() : limpia(w[0]).toLowerCase(); g.font = tipo; const m = g.measureText(s); fila.push({ w, s, tipo, n, an: (m.width + 70) * (tipo.includes("Gothic") ? 1.25 : 1), i: i++ }); } medidas.push(fila); }
    return { filas, medidas, esc: min(AN / max(...medidas.map(r => r.reduce((a, q) => a + q.an - 8, 0))), AL / (alto * filas.length), 1.25) }; };
  let hecho = mide(renglones(f.w)); if (ALTO) for (let n = 1; n <= min(5, f.w.length); n++) { const otro = mide(renglones(f.w, n)); if (otro.esc > hecho.esc * 1.02) hecho = otro; }
  const { filas, medidas, esc } = hecho;
  medidas.forEach((r, k) => { let x = X + (AN - r.reduce((a, q) => a + q.an - 8, 0) * esc) / 2; const y = Y + (AL - alto * filas.length * esc) / 2 + k * alto * esc;
    for (const q of r) { const d = t - q.w[1], ww = q.an * esc; if (d > -.09) { const golpe = d < .04 ? 1.55 : d < .12 ? 1.12 : 1, tw = Math.floor(t * 4 + rnd(q.n) * 4), clase = q.w[3] ? 2 : Math.floor(rnd(q.n + 5) * 2);
        g.save(); g.translate(x + ww / 2, y + alto * esc / 2 + (rnd(q.n + 3) - .5) * 26); g.rotate((rnd(q.n + 2) - .5) * .13 + (rnd(tw + q.n) - .5) * .012); g.scale(esc * golpe, esc * golpe); g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = 14; g.shadowOffsetX = 7; g.shadowOffsetY = 9;
        papelito(g, -q.an / 2 + 6, -108, q.an - 12, 212, q.n, [PAPEL.papel, PAPEL.tinta, PAPEL.golpe][clase]); g.shadowColor = "transparent"; g.fillStyle = [PAPEL.tinta, PAPEL.papel, CLARO()][clase]; g.font = q.tipo; g.textAlign = "center"; g.textBaseline = "alphabetic"; if (q.tipo.includes("Gothic")) g.scale(1.25, 1.12); if (/[ÁÉÍÓÚÑÜ]/.test(q.s)) { g.translate(0, 14); g.scale(1, .84); } g.fillText(q.s, 0, 72); g.restore(); }
      x += ww - 8 * esc; } }); }
const LAMINA = { ojo: 0, labios: 1, rayos: 2 }, SITIO = { ojo: [.03, .05, .62, .42], labios: [.05, .04, .90, .46], rayos: [.07, .03, .86, .43] };
// Vertical: cámara y sitio de la letra (arriba) de cada lámina, para que el dibujo quepa completo.
const ARRIBA = [.06, .10, .88, .25], EN_ALTO = { ojo: [.46, .30, .52], labios: [.08, .05, .82], rayos: [0, .04, .46], pulmones: [0, .42, .56], mano: [-.05, .38, .56], polilla: [0, .35, .5], rio: [0, .10, .75], cabeza: [-.03, .30, .62], rosas: [0, .30, .56], luna: [0, .46, .75], reloj: [0, .42, .54], ciudad: [0, .05, .85], vortice: [0, .22, 1] };
// Ajustes de una toma: rayos, sitio [x, y, ancho, alto] en 0..1, cam [x, y, acercamiento] o [desde, hasta], color {papel, tinta, golpe, frio}, fondo 0..4, titulo [[palabra, entra, sale, clave]], mira [x, y], cierra (segundo en que el ojo se cierra).
function dibuja(t0) {
  const t = Math.floor(t0 * 12 + .001) / 12, o = toma(t0), n = o.escena, k = avance(t, o), m = LAMINAS[n], v = n in LAMINA; escucha(t0); if (!m && !v) throw new Error(`Grabado no tiene la escena ${n}`);
  const base = { ...PAPEL }; Object.assign(PAPEL, o.color || {}); const golpes = (o.rayos || []).map(r => Array.isArray(r) ? r[0] : r), ult = golpes.filter(a => t0 >= a).at(-1), d = ult === undefined ? 9 : t0 - ult, fl = Math.exp(-d * 4);
  const parpado = ramp(t, o.a, o.a + .35) * (1 - hump(t % 3.7, 3.3, 3.42, 3.46, 3.6)) * (o.cierra ? 1 - ramp(t, o.cierra, o.cierra + 1.6) : 1), c0 = o.cam || (ALTO ? EN_ALTO[n] : m && m.cam) || [0, 0, 1], cam = Array.isArray(c0[0]) ? mix(c0[0], c0[1], k) : c0, llega = 1 + .14 * (1 - clamp((t - o.a) * 6)) + .035 * fl;
  MG.pasa(v ? "lamina" : n, null, { T: t, uModo: LAMINA[n] || 0, uP: t * 12, uK: k, uFlash: max(fl, n === "labios" ? nivel(VOZ, t0) : banda(MIX, t0, 1) * .8), uAbre: o.cierra && t > o.cierra ? parpado * 1.9 - .9 : max(.06, parpado), uAire: nivel(VOZ, t0) + .5 * sin(t * 1.6), uFondo: o.fondo ?? (m ? m.fondo : 0), uCam: [cam[0], cam[1], cam[2] * llega],
    uMira: o.mira || [sin(t * .9) * .14, .06 + cos(t * 1.3) * .05], cP: uno(PAPEL.papel), cT: uno(PAPEL.tinta), cG: uno(PAPEL.golpe), cF: uno(PAPEL.frio) });
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.drawImage(MG.canvas, 0, 0);
  if (n === "rayos" && d < 1.5) for (const l of [-1, 1]) { const x0 = W / 2 + (ALTO ? (l * .88 - cam[0]) * cam[2] * H / 2 : l * H * .44), y0 = ALTO ? H / 2 + (.28 + cam[1]) * cam[2] * H / 2 : H * .64, van = clamp(d / .12) * 8; for (const [an, c] of [[62, PAPEL.tinta], [44, PAPEL.papel], [30, PAPEL.golpe]]) { g.strokeStyle = c; g.lineWidth = an; g.lineJoin = "miter"; g.miterLimit = 4; g.beginPath(); g.moveTo(x0, y0); for (let i = 1; i <= van; i++) g.lineTo(x0 - l * i * W * (ALTO ? .03 : .035), y0 + i * (ALTO ? W * .05 : H * .034) + (i % 2 ? -1 : 1) * 46); g.stroke(); } }
  const f = frase(t0) || (o.titulo && o.titulo.some(w => t0 >= w[1] - .05 && t0 < w[2]) ? { w: o.titulo } : null), [x, y, w, h] = o.sitio || (ALTO ? ARRIBA : m ? m.sitio : SITIO[n]); if (f) recortes(t, f, [x * W, y * H, w * W, h * H]);
  g.save(); g.globalCompositeOperation = "multiply"; g.globalAlpha = .5; grano(); g.restore(); Object.assign(PAPEL, base);
}
