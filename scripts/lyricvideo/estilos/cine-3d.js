// Cine 3D: trazado de rayos. Sin personajes: la historia se cuenta con lugares, luz y ausencias. Escenas: cuarto, vidrio, ciudad y, en carretera, camino, coche, asiento, banca, espejo.
// Proporción de la textura de la letra: 2 a 1 en horizontal, cuadrada en vertical. PV elige el texto del sombreador según el formato.
const RAZON = ALTO ? "1." : ".5", PV = (ancho, alto) => ALTO ? alto : ancho;
const CINE = GLSL + `uniform float uFlash, uSeed; uniform vec3 uRo, uLook; uniform float uF; uniform sampler2D A, Bk, Tx, Ha;
float vn3(vec3 p){float z=floor(p.z),f=fract(p.z);f=f*f*(3.-2.*f);return mix(vn(p.xy+z*37.17),vn(p.xy+(z+1.)*37.17),f);}
float fbm3(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn3(p);p=p*2.03+7.1;a*=.5;}return s;}
vec3 rayo(vec2 uv){vec3 w=normalize(uLook-uRo),u=normalize(cross(vec3(0,1,0),w)),v=cross(w,u);return normalize(u*uv.x+v*uv.y+w*uF);}
`;
const CIUDAD = `
vec3 cielo(vec3 d){float y=max(d.y,0.);vec2 q=d.xz/(y+.22);float n=fbm(q*1.3+vec2(T*.02,0));
 vec3 c=mix(vec3(.085,.035,.07),vec3(.008,.012,.03),smoothstep(0.,.55,y));c+=vec3(.10,.035,.06)*n*exp(-y*3.);c+=vec3(.5,.6,1.)*uFlash*(.10+.55*n*n);
 float a=atan(d.x,d.z),yy=y*1.0,x0=mix(-.45,.5,h11(uSeed)); float px=x0+(fbm(vec2(yy*7.,uSeed*9.))-.5)*.34+(vn(vec2(yy*46.,uSeed*3.))-.5)*.035;
 float dd=abs(a-px); float br=x0+(fbm(vec2(yy*9.,uSeed*5.+4.))-.5)*.75+(vn(vec2(yy*50.,uSeed))-.5)*.03; float d2=abs(a-br);
 c+=vec3(.75,.82,1.)*uFlash*(.0028/(dd+.0009)+.0009/(d2+.0009)*step(.18,yy))*smoothstep(.02,.1,yy);return c;}
vec3 letrero(vec2 p){vec2 u=${PV("vec2(p.x/104.+.5,(p.y-9.)/52.)", "vec2(p.x/54.+.5,(p.y-13.)/54.)")};if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return vec3(0);vec3 k=textureLod(Tx,u,0.).rgb,a=textureLod(Ha,u,0.).rgb;return k*1.7+a*a*.35;}
vec3 ciudad(vec3 ro,vec3 rd,float letras,out float dist){
 vec3 col=cielo(rd);dist=900.;float S=27.;vec3 glow=vec3(0);
 // orilla y faroles
 float tz=(58.-ro.z)/rd.z; if(tz>0.){vec3 p=ro+rd*tz; if(letras>.5)glow+=letrero(p.xy);
  float lx=(floor(p.x/17.)+.5)*17.,dl=length(p.xy-vec2(lx,8.2));glow+=vec3(1.,.55,.22)*(.10/(dl*dl+.05)+.012/(dl+.2)); 
  if(p.y>0.&&p.y<3.4){dist=tz;float st=.6+.4*vn(p.xy*vec2(.7,2.));return vec3(.02,.014,.016)*st+vec3(1.,.5,.2)*.05*exp(-abs(p.x-lx)*.22)*st+uFlash*vec3(.03,.035,.05)+glow;}
 }
 float t0=(70.-ro.z)/rd.z;if(t0>0.&&rd.y<.75){
  vec2 p=(ro+rd*t0).xz,c=floor(p/S),sd=sign(rd.xz),id=1./max(abs(rd.xz),1e-5),tm=((c+max(sd,0.))*S-p)*sd*id;float t=t0;
  for(int i=0;i<44;i++){
   float r=h21(c+3.1),r2=h21(c+71.7);vec2 ce=(c+.5)*S+(h22(c)-.5)*5.;vec2 hw=vec2(mix(6.5,10.5,r2),mix(6.5,10.5,r));
   float cen=exp(-pow((ce.x-18.)/95.,2.)),h=mix(16.,52.,r*r)+cen*90.*pow(r2,2.2)*smoothstep(80.,170.,ce.y); if(r<.12)h=0.;
   vec3 bc=vec3(ce.x,h*.5,ce.y),bh=vec3(hw.x,h*.5,hw.y),m=1./rd,n=m*(ro-bc),k=abs(m)*bh,a1=-n-k,a2=-n+k;float tN=max(max(a1.x,a1.y),a1.z),tF=min(min(a2.x,a2.y),a2.z),techo=h;
   if(h>30.&&r2>.3){float h2=h*mix(1.12,1.38,h11(r*77.));vec3 b2=vec3(hw.x*.62,h2*.5,hw.y*.62);n=m*(ro-vec3(ce.x,h2*.5,ce.y));k=abs(m)*b2;vec3 c1=-n-k,c2=-n+k;float n2=max(max(c1.x,c1.y),c1.z),f2=min(min(c2.x,c2.y),c2.z);if(n2<f2&&n2>0.&&(tN>=tF||n2<tN)){tN=n2;tF=f2;a1=c1;techo=h2;}
    if(h2>70.){vec3 pt=vec3(ce.x,h2+7.,ce.y)-ro;float ta=dot(pt,rd),dl=length(pt-rd*ta);glow+=vec3(1.,.06,.04)*.35/(dl*dl+.35)*smoothstep(-.2,.6,sin(T*2.2+r*20.))*exp(-ta*.002);vec2 e2=normalize(rd.xz);float ax=abs(pt.x*e2.y-pt.z*e2.x),al=ro.y+rd.y*length(pt.xz)/length(rd.xz);if(ax<.16&&al>h2&&al<h2+7.&&length(pt.xz)<min(tN<tF?tN:9e3,9e3))glow+=vec3(.012,.010,.014);}}
   if(h>0.&&tN<tF&&tF>0.&&tN>0.){vec3 q=ro+rd*tN;dist=tN;vec3 e=vec3(0);
     if(a1.y<max(a1.x,a1.z)){float hx=a1.x>a1.z?q.z:q.x,side=a1.x>a1.z?1.:0.;vec2 g=vec2(hx/mix(1.15,1.9,r),q.y/2.5),gi=floor(g),gf=fract(g);float z=h21(gi+c*13.+side*7.);
      float piso=step(.93,h21(vec2(gi.y,c.x*3.+c.y)));float on=step(mix(.86,.66,r2),z)*(1.-piso)+piso*step(.15,z);float vent=smoothstep(.12,.2,gf.x)*smoothstep(.88,.8,gf.x)*smoothstep(.2,.28,gf.y)*smoothstep(.86,.78,gf.y);
      float w=h21(gi*1.7+c);vec3 lc=mix(vec3(1.,.56,.24),vec3(1.,.8,.55),w);lc=mix(lc,vec3(.5,.72,1.),step(.78,h21(c+5.)));lc=mix(lc,vec3(1.,.18,.4),step(.985,w));
      e+=lc*on*vent*mix(.10,1.25,w*w*w)*(.55+.6*gf.y)*(.65+.35*vn(g*vec2(5.,3.)));
      float col_=smoothstep(.10,.0,abs(fract(hx/mix(1.15,1.9,r)/4.)-.5)-.44),corn=smoothstep(.12,.0,abs(fract(q.y/17.5)-.03)),filo=smoothstep(1.3,.2,techo-q.y);
      vec3 piedra=mix(vec3(.020,.015,.022),vec3(.030,.018,.016),step(.5,r2))*(.55+.45*vn(q.xy*.6)+.35*vn(q.zy*3.));
      e+=piedra*(1.-vent)*(1.+1.6*corn+1.2*filo+.5*col_)*(side>.5?.7:1.25)+vec3(.05,.07,.12)*vent*.22;e*=mix(1.,.25,corn*.8); e+=uFlash*vec3(.11,.13,.19)*(side>.5?1.:.45);
      e+=vec3(.26,.09,.07)*exp(-q.y*.09)*.35;
     } else e=vec3(.014,.013,.018)+vec3(.03,.014,.02)*vn(q.xz*.8);
     float nf=1.-exp(-(tN-55.)*.0036);vec3 fc=vec3(.045,.032,.062)+vec3(.075,.045,.065)*exp(-q.y*.03)+uFlash*vec3(.16,.19,.28);col=mix(e,fc,clamp(nf,0.,1.));break;}
   if(tm.x<tm.y){t=t0+tm.x;tm.x+=S*id.x;c.x+=sd.x;}else{t=t0+tm.y;tm.y+=S*id.y;c.y+=sd.y;} if(t>620.)break;
  }}
 return col+glow;}
vec3 mundo(vec3 ro,vec3 rd,float letras,vec2 semilla){float d;if(rd.y>=-.0005)return ciudad(ro,rd,letras,d);
 float t=-ro.y/rd.y;vec3 p=ro+rd*t;float lz=(58.-ro.z)/rd.z;if(lz>0.&&lz<t)return ciudad(ro,rd,letras,d);
 float at=1./(1.+t*.018);vec2 q=p.xz*vec2(.32,.5);float e=.06;
 #define OLA(v) (fbm((v)+vec2(T*.35,T*.6))*.8+vn((v)*3.1-vec2(T*.9,T*.4))*.16+vn((v)*9.+T)*.03)
 float a=OLA(q),b=OLA(q+vec2(e,0)),c=OLA(q+vec2(0,e));vec3 n=normalize(vec3((a-b)/e*.10*at,1.,(a-c)/e*.17*at));
 vec3 s=vec3(0);for(int i=0;i<3;i++){float j=h21(semilla+float(i)*3.7)-.5;vec3 m=normalize(n+vec3(j*.012,0.,(h21(semilla.yx+float(i))-.5)*.075));vec3 r=reflect(rd,m);r.y=abs(r.y)+.001;s+=min(ciudad(p,r,letras,d),vec3(5.));}
 s/=3.;float fr=.06+.94*pow(1.-clamp(dot(-rd,n),0.,1.),5.);return s*mix(.35,1.,fr)*vec3(.86,.93,1.)+vec3(.003,.005,.010)+vec3(.05,.03,.045)*(1.-exp(-t*.004));}
`;
const P = {};
P.ciudad = CINE + CIUDAD + `uniform float uLetras;void main(){vec3 s=vec3(0);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2),float(i/2))*.5-.25;vec2 uv=(2.*(gl_FragCoord.xy+o)-R)/R.y;s+=min(mundo(uRo,rayo(uv),uLetras,gl_FragCoord.xy+float(i)*9.),vec3(9.));}O=vec4(s*.25,1);}`;
P.bokeh = CINE + `uniform float uRad;void main(){vec2 u=gl_FragCoord.xy/R;vec3 s=vec3(0);float w=0.;for(int i=0;i<110;i++){float f=float(i),r=sqrt((f+.5)/110.),a=f*2.39996;vec2 o=vec2(cos(a),sin(a))*r*uRad*vec2(R.y/R.x,1.);vec3 c=textureLod(A,u+o,1.).rgb;float k=1.+dot(c,vec3(.4))*5.*(.75+.5*r);s+=c*k;w+=k;}O=vec4(s/w,1);}`;
P.cuarto = CINE + `
const vec3 DIR=vec3(.8826,-.052,-.4673);
float caja(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float gMat;
float mapa(vec3 p){
 float d=p.y;gMat=0.;float x=5.-p.z;if(x<d){d=x;gMat=1.;}x=p.x+3.7;if(x<d){d=x;gMat=1.;}x=2.85-p.y;if(x<d){d=x;gMat=1.;}
 float pared=2.6-p.x,hueco=caja(p-vec3(2.7,1.7,3.1),vec3(.6,.82,1.12),.01);pared=max(pared,-hueco);if(pared<d){d=pared;gMat=1.;}
 vec3 w=p-vec3(2.68,1.7,3.1);float marco=min(min(caja(w,vec3(.03,.82,.028),.008),caja(w-vec3(0,.12,0),vec3(.03,.026,1.12),.008)),max(caja(w,vec3(.05,.88,1.18),.01),-caja(w,vec3(.2,.80,1.10),.01)));if(marco<d){d=marco;gMat=2.;}
 float al=caja(p-vec3(2.62,.86,3.1),vec3(.14,.025,1.25),.01);if(al<d){d=al;gMat=2.;}
 for(int i=0;i<2;i++){float zc=i==0?1.78:4.42;vec3 c=p-vec3(2.42,1.42,zc);float on=.05*sin(p.z*34.+sin(p.y*1.3)*.8)+.02*sin(p.z*71.);float k=(caja(c-vec3(on*(.5+.5*smoothstep(2.6,.4,p.y)),0,0),vec3(.035,1.28,.3),.02))*.55;if(k<d){d=k;gMat=3.;}}
 if(p.y<1.6&&p.x<1.8){
  float base=caja(p-vec3(-.55,.2,3.75),vec3(1.12,.1,1.2),.02);if(base<d){d=base;gMat=2.;}
  float cab=caja(p-vec3(-.55,.62,4.93),vec3(1.2,.55,.045),.03);if(cab<d){d=cab;gMat=2.;}
  float ar=fbm(p.xz*2.6+vec2(p.y*2.,0))*.10+fbm(p.zx*vec2(6.,3.)+4.)*.035;
  float col=caja(p-vec3(-.55,.42,3.75),vec3(1.1,.15,1.18),.09);
  float man=caja(p-vec3(-.62,.50,3.25),vec3(1.2,.12,.78),.11)-ar*.9+.04;float caida=caja(p-vec3(-1.72,.36,3.2),vec3(.06,.28,.7),.05)-ar*.5+.02;
  float cama=smin(col-.01*fbm(p.xz*9.),smin(man,caida,.12),.06)*.7;if(cama<d){d=cama;gMat=4.;}
  for(int i=0;i<2;i++){vec3 c=p-vec3(i==0?-1.08:-.02,.70,4.52);c.yz=mat2(.94,.34,-.34,.94)*c.yz;float hund=i==1?.09*exp(-dot(c.xz,c.xz)*14.):0.;c.y+=hund;float al=(caja(c,vec3(.44,.115,.27)*(1.-.12*dot(c.xz,c.xz)*3.),.11)-.018*fbm(c.xz*7.+float(i)*5.))*.75;if(al<d){d=al;gMat=4.;}}
 }
 return d;}
vec3 normal(vec3 p){vec2 e=vec2(.0015,0);float d=mapa(p);return normalize(vec3(mapa(p+e.xyy)-mapa(p-e.xyy),mapa(p+e.yxy)-mapa(p-e.yxy),mapa(p+e.yyx)-mapa(p-e.yyx)));}
float sombra(vec3 p,vec3 l,float m){float s=1.,t=.02+.05*h21(gl_FragCoord.xy+T);for(int i=0;i<40;i++){float h=mapa(p+l*t);s=min(s,7.*h/t);t+=clamp(h*.8,.02,.16);if(s<.01||t>m)break;}return clamp(s,0.,1.);}
vec3 haz(vec3 p,float borroso){float k=(2.6-p.x)/DIR.x;vec3 q=p+DIR*k;vec2 u=vec2((q.z-2.)/2.2,(q.y-.9)/1.6);vec2 b=smoothstep(vec2(-.012),vec2(.012),u)*smoothstep(vec2(1.012),vec2(.988),u);float in_=b.x*b.y;if(in_<=0.)return vec3(0);
 float cruz=smoothstep(.007,.016,abs(u.x-.5))*smoothstep(.01,.022,abs(u.y-.575));cruz=mix(1.,cruz,.45);vec2 v=${PV("vec2(u.x*1.17,(u.y-.5)*1.1+.5)", "vec2((u.x-.5)*2.7+.5,(u.y-.5)*1.1+.5)")};vec3 l=mix(textureLod(Tx,v,0.).rgb,textureLod(Ha,v,0.).rgb*1.2,borroso);
 float gotas=.75+.5*fbm(u*vec2(26.,9.)+vec2(0,T*.6));return in_*cruz*(l*1.0+vec3(.028,.035,.075)*gotas);}
vec3 fuera(vec3 rd,vec3 p){vec2 u=vec2(.5+(3.1-p.z)*.30-rd.z*.12,.52+(p.y-1.7)*.42+rd.y*.25);vec2 g=vec2(p.z*15.,p.y*9.);vec2 id=floor(g),f=fract(g)-.5;vec2 r=h22(id);vec2 o=f-(r-.5)*.6;float d=smoothstep(.2*r.x+.03,.0,length(o));float cor=smoothstep(.05,.0,abs(fract(p.z*7.+sin(p.y*7.)*.06)-.5))*step(.72,h21(vec2(floor(p.z*7.),floor(p.y*1.3+T*.7))));
 return textureLod(Bk,u+o*d*.35+cor*.02,0.).rgb*(1.+d*.8+cor*.4);}
void main(){vec3 tot=vec3(0);for(int a=0;a<2;a++){vec2 uv=(2.*(gl_FragCoord.xy+(a==0?vec2(-.25,.2):vec2(.25,-.2)))-R)/R.y;vec3 ro=uRo,rd=rayo(uv);float t=0.,m=0.;bool sale=false;
 for(int i=0;i<130;i++){vec3 p=ro+rd*t;if(p.x>2.79){sale=true;break;}float d=mapa(p);if(d<.0012*max(t,.6))break;t+=d*.92;if(t>14.)break;}
 vec3 p=ro+rd*t,c;mapa(p);m=gMat;
 if(sale)c=fuera(rd,p)*1.25+uFlash*vec3(.6,.7,1.);
 else{vec3 n=normal(p);vec3 alb=vec3(.30,.27,.27);float esp=.04;
  if(m<.5){float tb=floor(p.x/.17);alb=vec3(.10,.062,.042)*(.65+.6*h11(tb))*(.7+.5*fbm(vec2(p.x*22.,p.z*1.4+tb*3.)));esp=.35;}
  else if(m<1.5){alb=vec3(.33,.31,.33)*(.86+.18*fbm(p.xy*3.+p.zz*2.))*(.96+.06*vn(p.xy*90.));}
  else if(m<2.5){alb=vec3(.07,.045,.035)*(.7+.6*fbm(p.xy*vec2(3.,14.)));esp=.25;}
  else if(m<3.5)alb=vec3(.20,.09,.10);else{alb=vec3(.62,.60,.62)*(.93+.1*vn(p.xz*160.));esp=.02;}
  vec3 L=vec3(2.45,1.75,3.0)-p;float l2=dot(L,L);L/=sqrt(l2);float nl=max(dot(n,L),0.),sh=sombra(p+n*.01,L,sqrt(l2));
  vec3 luz=(vec3(.20,.30,.60)*2.1+uFlash*vec3(2.2,2.6,3.6))*nl*max(L.x*.9+.1,0.)*sh/(.35+l2*.42);
  float rosa=.55+.45*exp(-fract((T-.172)/.88848)*4.);luz+=vec3(.75,.10,.24)*rosa*.42*max(dot(n,normalize(vec3(.8,-.05,-.45))),0.)*sh/(.5+l2*.4);
  vec3 hz=haz(p,0.);float hs=max(dot(n,DIR),0.);if(hs>0.&&max(hz.r,hz.b)>.002)hs*=smoothstep(.0,.4,sombra(p+n*.012,DIR,(2.4-p.x)/DIR.x));luz+=hz*hs*5.5;
  float ao=clamp(mapa(p+n*.12)/.12,0.,1.)*.6+.4*clamp(mapa(p+n*.4)/.4,0.,1.);luz+=(vec3(.044,.050,.082)+texture(Ha,vec2(.5,.5)).rgb*.05+uFlash*.12)*ao;
  vec3 hv=normalize(L-rd);c=alb*luz+esp*vec3(.35,.45,.8)*pow(max(dot(n,hv),0.),48.)*sh/(.4+l2*.4);
  if(m<.5){vec3 r=reflect(rd,n);float kx=(2.6-p.x)/max(r.x,1e-3);vec3 q=p+r*kx;if(r.x>0.&&q.y>.9&&q.y<2.5&&q.z>2.&&q.z<4.2)c+=textureLod(Bk,vec2(.5+(3.1-q.z)*.3,.52+(q.y-1.7)*.42),3.).rgb*.22*pow(1.-clamp(dot(-rd,n),0.,1.),2.);}
 }
 float tm=min(t,8.),pa=tm/34.,jit=h21(gl_FragCoord.xy+float(a)*3.1);vec3 v=vec3(0);float tr=1.;for(int i=0;i<34;i++){float s=(float(i)+jit)*pa;vec3 q=ro+rd*s;float hu=fbm3(q*vec3(1.5,1.1,1.5)+vec3(T*.10,-T*.16,T*.05));float e=smoothstep(.40,.78,hu);
   vec2 cb=(q.xz-vec2(-.15,3.7))/vec2(.55,.75);float alma=exp(-dot(cb,cb)*1.6)*smoothstep(.55,1.,q.y)*smoothstep(2.6,1.2,q.y);float de=.035+.20*e+alma*1.1*e;
   float d2=dot(vec3(2.4,1.7,3.)-q,vec3(2.4,1.7,3.)-q);v+=tr*de*pa*(haz(q,.75)*.36+(vec3(.10,.14,.30)+uFlash*vec3(.9,1.,1.4))/(.6+d2)*.55);tr*=exp(-de*pa*.55);}
 tot+=min(c*tr+v,vec3(8.));}
 O=vec4(tot*.5,1);}`;
P.vidrio = CINE + `
float gota(vec2 u,float s,float dens,out float cola){cola=0.;vec2 g=u*vec2(s,s*.42);float cx=floor(g.x);g.y+=T*(.16+.20*h11(cx+s))+h11(cx*3.7+s)*7.;vec2 id=vec2(cx,floor(g.y)),f=fract(g);float r=h21(id+s);if(r>dens)return 0.;
 float x=.5+(h21(id+9.)-.5)*.5+sin(u.y*17.+r*6.)*.05;float sube=fract(T*(.10+.12*r)+r*8.);float y=.18+.55*(1.-smoothstep(0.,.8,sube));vec2 d=(f-vec2(x,y))*vec2(1.,2.38);float tam=.13+.10*r;float k=smoothstep(tam,tam*.25,length(d*vec2(1.,d.y>0.?.72:1.1)));
 cola=smoothstep(.10,.03,abs(f.x-x))*smoothstep(y,y+.06,f.y)*smoothstep(1.,.55,f.y);return k;}
float fijas(vec2 u,float s){vec2 g=u*s,id=floor(g),f=fract(g)-.5;vec2 r=h22(id+s);float v=fract(T*.05+r.x*9.);return smoothstep(.30*r.y+.05,.0,length(f-(r-.5)*.65))*step(.45,h21(id*1.3))*smoothstep(0.,.1,v)*smoothstep(1.,.7,v);}
vec2 agua(vec2 u){float c1,c2,c3;float h=gota(u,7.,.62,c1)+gota(u*1.0+3.3,12.,.5,c2)*.8;float g=fijas(u,24.)*.6+fijas(u+5.,46.)*.35;return vec2(h+g+c1*.10+c2*.07,clamp(c1+c2+h*1.5+g*.8,0.,1.));}
void main(){vec2 u=gl_FragCoord.xy/R,uv=(2.*gl_FragCoord.xy-R)/R.y;float z=uF;vec2 w=uv/z;vec2 e=vec2(.0016,0);vec2 a=agua(w);vec2 n=vec2(agua(w+e.xy).x-a.x,agua(w+e.yx).x-a.x)/e.x*.022;
 vec2 tu=${PV("vec2((w.x-.10)/3.0+.5,w.y/1.5+.5)", "vec2(w.x/1.02+.5,(w.y-.14)/1.02+.5)")};float le=0.,bor=0.;vec2 ng=vec2(0);if(tu.x>0.&&tu.x<1.&&tu.y>0.&&tu.y<1.){le=texture(Tx,tu).r;vec2 q=vec2(.0016,0);ng=vec2(texture(Tx,tu+q).r-texture(Tx,tu-q).r,texture(Tx,tu+q.yx*2.).r-texture(Tx,tu-q.yx*2.).r);bor=length(ng);}
 float claro=clamp(max(a.y,le),0.,1.);float vaho=(.80+.20*fbm(w*5.))*(1.-.35*smoothstep(.5,1.9,length(uv)))*(1.-claro);vaho*=mix(.72,1.,uLetrasB_);
 vec2 pos=u+n*.16-ng*.018;vec3 nit=mix(textureLod(Bk,pos,0.).rgb,textureLod(A,pos,1.2).rgb,le*.35);vec3 emp0=textureLod(Bk,u+(vn(w*90.)-.5)*.004,4.6).rgb*1.05+textureLod(Bk,u,6.).rgb*.35;
 vec3 emp=mix(vec3(dot(emp0,vec3(.33))),emp0,.55);float gr=.93+.07*vn(w*420.);nit=mix(vec3(dot(nit,vec3(.3,.5,.2))),nit,.5)*vec3(.62,.92,1.32)*mix(1.,.6,le);vec3 c=mix(nit*1.0,(emp*.60+vec3(.085,.10,.135)+uFlash*vec3(.35,.42,.6))*gr,vaho);c+=bor*le*vec3(.05,.06,.08)+max(dot(normalize(vec3(-n*3.,1.)),normalize(vec3(-.4,.7,.6)))-.86,0.)*a.x*vec3(.6,.75,1.)*.9;
 float mx=smoothstep(.10,.0,abs(uv.x+1.72)-.075),my=smoothstep(.12,.0,abs(uv.y-1.12)-.08);c*=1.-.94*max(mx,my);O=vec4(max(c,0.),1);}`.replace("uLetrasB_", "1.");
// Carretera de noche: camino (afuera), coche (parabrisas), asiento (la ventana del copiloto), banca (el lugar vacío, de frente) y espejo (lo que viene atrás).
// uKm: metros recorridos. uHora: 0 noche, 1 sale el sol. uLobo: x, y, z y fuerza de los ojos. uLet: letrero de neón x, y, z, ancho.
const RUTA = `
uniform float uKm,uHora,uFaro,uAtras,uArena,uCartas,uLobo4;uniform vec3 uLobo;uniform vec4 uLet;
float curva(float z){return 9.*sin(z*.0061)+4.*sin(z*.0137+1.);}
float eje(float z){float d=(curva(uKm+1.)-curva(uKm-1.))*.5;return curva(z+uKm)-curva(uKm)-d*z-1.75;}
vec3 amanece(vec3 d){float y=max(d.y,0.),a=atan(d.x,d.z),h=uHora,sol=exp(-pow((a-.22)/.95,2.));
 vec3 n=mix(vec3(.050,.066,.125),vec3(.007,.012,.036),smoothstep(0.,.55,y))+vec3(.05,.035,.06)*exp(-y*11.);
 vec3 m=mix(vec3(.95,.36,.13)*(.35+.95*sol),vec3(.30,.16,.27),smoothstep(0.,.16,y));m=mix(m,vec3(.055,.085,.20),smoothstep(.10,.62,y));
 return mix(n,m,smoothstep(.15,1.,h));}
vec3 cieloR(vec3 d){float y=max(d.y,0.),a=atan(d.x,d.z);vec3 c=amanece(d);
 vec2 q=d.xz/(y+.16);float nb=smoothstep(.42,.85,fbm(q*.8+vec2(T*.012,uKm*.0008)));c=mix(c,c*.45+mix(vec3(.012,.014,.022),vec3(.75,.26,.16)*exp(-y*4.),uHora)*.8,nb*.8);
 vec2 g=vec2(a*cos(asin(min(y,1.))),asin(min(y,1.)))*74.,id=floor(g);vec2 r=h22(id+7.);float s=step(.83,h21(id))*smoothstep(.10+.09*r.x,.0,length(fract(g)-.2-.6*r));
 c+=s*vec3(.75,.85,1.)*(.25+1.6*r.y*r.y*r.y)*(1.-nb)*(1.-smoothstep(.1,.7,uHora))*(.75+.25*sin(T*3.+r.x*40.))*smoothstep(.0,.12,y);
 c+=vec3(.55,.65,1.)*uFlash*(.10+.8*nb);
 if(uFlash>.001){float x0=mix(-.55,.6,h11(uSeed)),px=x0+(fbm(vec2(y*7.,uSeed*9.))-.5)*.34+(vn(vec2(y*46.,uSeed*3.))-.5)*.035,dd=abs(a-px);c+=vec3(.75,.82,1.)*uFlash*.0030/(dd+.0009)*smoothstep(.02,.06,y);}
 if(uHora>.55){float dl=length(vec2(a-.22,(d.y-mix(-.05,.165,smoothstep(.55,1.,uHora)))));c+=vec3(1.,.50,.18)*(smoothstep(.045,.038,dl)*5.+.030/(dl*dl+.02)*.35)*smoothstep(.55,.8,uHora);}
 float aa=a+uKm*.00012;float m2=.050+.085*fbm(vec2(aa*2.6+3.,1.)),m1=.018+.055*fbm(vec2(aa*5.+11.,4.));
 vec3 lej=mix(vec3(.020,.026,.050),vec3(.30,.13,.15),uHora),cer=mix(vec3(.008,.010,.020),vec3(.085,.040,.060),uHora);
 c=mix(lej+uFlash*.06,c,smoothstep(m2-.002,m2+.002,d.y));c=mix(cer+uFlash*.03,c,smoothstep(m1-.002,m1+.002,d.y));return c;}
float faro(vec3 p){float z=p.z-1.6;if(z<0.)return 0.;float w=1.5+z*.34;return uFaro*(exp(-pow((p.x+.3)/w,2.))*.85+.25*exp(-pow((p.x-1.)/(w*1.5),2.)))*smoothstep(.0,5.,z)*exp(-z/30.)*smoothstep(3.2+z*.05,.4,p.y);}
vec3 luzR(vec3 p){vec3 l=vec3(1.,.83,.60)*faro(p)*2.3;l+=uAtras*vec3(1.,.07,.035)*1.1*exp(-length(p*vec3(.6,1.,.8))/5.5);
 l+=mix(vec3(.030,.040,.075),vec3(.55,.27,.20),smoothstep(.1,1.,uHora))+uFlash*vec3(.55,.65,.95);
 if(uLet.w>0.){vec3 k=textureLod(Ha,vec2(.5),7.).rgb;vec3 v=p-vec3(uLet.x,uLet.y,uLet.z);l+=k*uLet.w*1.3/(6.+dot(v,v)*.16);}return l;}
float arenaH(vec2 q){float o=sin(q.y*5.5+fbm(q*.55)*9.)*.5+.5;float h=o*.030+fbm(q*2.1)*.09;
 float z=q.y/.78,i=floor(z),s=mod(i,2.)*2.-1.;vec2 f=vec2(q.x-.35-s*.15-sin(i*.31)*.22,(fract(z)-.5)*.78);float borra=smoothstep(26.,7.,q.y-uKm);
 float e=length(f*vec2(1./.075,1./.17))-1.;return h-(smoothstep(.35,-.5,e)*.085-smoothstep(.6,.0,abs(e-.35))*.022)*borra;}
vec3 suelo(vec3 ro,vec3 rd,float t){vec3 p=ro+rd*t;float w=p.z+uKm,rx=p.x-eje(p.z),aa=t*.0016/max(abs(rd.y),.05)*.4;vec3 L=luzR(p);
 vec3 ar=mix(vec3(.17,.125,.085),vec3(.075,.062,.045),smoothstep(.45,.72,fbm(vec2(p.x,w)*.33)))*(.65+.6*fbm(vec2(p.x,w)*2.3))*(.8+.4*vn(vec2(p.x,w)*17.));
 if(uArena>.5){vec2 q=vec2(p.x,w);float e=.02+t*.002,h=arenaH(q);vec3 n=normalize(vec3(h-arenaH(q+vec2(e,0)),e*1.0,h-arenaH(q+vec2(0,e))));vec3 l=normalize(vec3(-.75,.34,-.42));return vec3(.40,.28,.18)*(.85+.3*vn(q*40.))*L*(.10+2.0*max(dot(n,l),0.));}
 float asf=smoothstep(4.25+.25*vn(vec2(w*2.,1.)),4.0,abs(rx));vec3 as=vec3(.042,.043,.048)*(.7+.5*fbm(vec2(rx,w)*1.6)+.35*vn(vec2(rx,w)*34.));
 as*=1.-.45*smoothstep(.05+aa,.0,abs(fract(rx*.11+fbm(vec2(rx*.4,w*.13))*1.8)-.5)*3.);float hu=exp(-pow((abs(rx-1.75)-.85)/.35,2.));as*=1.-.22*hu;
 vec3 pint=vec3(0);float g=.065;float am=smoothstep(g+aa,g,abs(rx))*step(fract(w/11.),.42)*g/(g+aa*.35);float bl=smoothstep(g+aa,g,abs(abs(rx)-3.55))*g/(g+aa*.35);
 float gas=.55+.45*smoothstep(.28,.55,fbm(vec2(rx*3.,w)*2.2));pint=(vec3(.95,.60,.10)*am+vec3(.78,.78,.74)*bl)*gas;
 vec3 c=mix(ar,as,asf);c=c*L+pint*L*1.15;
 float fr=pow(1.-min(abs(rd.y),1.),7.);vec3 r=vec3(rd.x,abs(rd.y)+.01,rd.z);c+=asf*fr*amanece(r)*.35;
 if(uLet.w>0.&&asf>.0){vec3 rr=reflect(rd,normalize(vec3((vn(vec2(rx,w)*7.)-.5)*.05,1.,(vn(vec2(w,rx)*6.)-.5)*.10)));float k=(uLet.z-p.z)/rr.z;if(k>0.){vec2 u=((p+rr*k).xy-uLet.xy)/vec2(uLet.w,uLet.w*${RAZON})+.5;if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)c+=asf*textureLod(Ha,u,1.).rgb*.20;}}
 return c;}
float tri(vec2 p,vec2 a,vec2 b,vec2 c){vec2 e=b-a,f=c-b,g=a-c;float s=sign(e.x*g.y-e.y*g.x);vec3 d=vec3(s*((p.x-a.x)*e.y-(p.y-a.y)*e.x)/length(e),s*((p.x-b.x)*f.y-(p.y-b.y)*f.x)/length(f),s*((p.x-c.x)*g.y-(p.y-c.y)*g.x)/length(g));return -min(d.x,min(d.y,d.z));}
void lobo(vec3 ro,vec3 rd,float tm,inout vec3 c){if(uLobo4<=0.)return;vec3 o=uLobo-ro;float ta=dot(o,rd);if(ta<0.||ta>tm+1.)return;vec3 q=ro+rd*ta-uLobo;vec3 s=normalize(vec3(o.z,0,-o.x));vec2 p=vec2(dot(q,s),q.y)/1.45;p.y+=.012*sin(T*9.);
 float pe=(vn(p*vec2(64.,20.))-.5)*.045;vec2 e=vec2(abs(p.x),p.y);
 float lomo=min((length((p-vec2(0,-.07))/vec2(.235,.215))-1.)*.2,max(abs(e.x-.125)-.045,max(p.y,-.66-p.y)));
 float cab=min((length((p-vec2(0,.0))/vec2(.142,.128))-1.)*.13,tri(e,vec2(.0,-.24),vec2(.105,-.02),vec2(-.10,-.02)));cab=min(cab,tri(e,vec2(.030,.09),vec2(.140,.045),vec2(.128,.255)))+pe*.6;float d=min(lomo+pe,cab);
 float px=ta*.0012;float si=smoothstep(px,-px,d)*uLobo4;
 vec3 L=luzR(uLobo);float borde=max(smoothstep(-.06,.0,d),smoothstep(.0,.035,cab)*smoothstep(.09,.035,cab)*.0+smoothstep(-.035,.0,-abs(cab))*.8);float hoc=smoothstep(.012,-.01,tri(e,vec2(.0,-.215),vec2(.050,-.03),vec2(-.05,-.03)));float nar=smoothstep(.026,.018,length((p-vec2(0,-.175))*vec2(1.,1.4)));c=mix(c,vec3(.085,.078,.074)*(.35+.9*vn(p*vec2(80.,26.)))*L*(.22+1.3*borde+.9*hoc)*(1.-.9*nar)+amanece(vec3(.2,.1,1.))*borde*.16,si);
 float par=1.-smoothstep(.965,.99,sin(T*1.13+2.))*1.;vec2 ej=vec2(abs(p.x)-.058,(p.y-.004-abs(p.x)*.28)/max(par,.05));float k=length(ej*vec2(1.,1.5));float r=max(.019,ta*.0022);
 c+=uLobo4*par*vec3(1.,.70,.20)*(smoothstep(r,r*.55,k)*4.5+.55/(1.+pow(k/(ta*.0052),2.)*3.));}
vec3 rota(vec3 v,vec3 a){float s=sin(a.x),c=cos(a.x);v.yz=mat2(c,s,-s,c)*v.yz;s=sin(a.y);c=cos(a.y);v.xz=mat2(c,s,-s,c)*v.xz;s=sin(a.z);c=cos(a.z);v.xy=mat2(c,s,-s,c)*v.xy;return v;}
void cartas(vec3 ro,vec3 rd,float tm,inout vec3 c){if(uCartas<=0.)return;for(int i=0;i<16;i++){float f=float(i),v=.10+.07*h11(f*3.1),ph=fract(T*v+h11(f*7.7)),q=floor(T*v+h11(f*7.7));vec3 o=vec3((h11(f*1.7+q)-.5)*7.*(.35+.65*(1.-ph)),.5+2.6*h11(f*5.3+q)+.4*sin(T*1.7+f),mix(17.,1.2,ph));
  vec3 a=vec3(T*(1.1+h11(f))+f,T*(.8+h11(f+9.))+f*2.,f);vec3 lo=rota(ro-o,a),ld=rota(rd,a);float t=-lo.z/ld.z;if(t<0.||t>tm)continue;vec2 p=(lo+ld*t).xy/vec2(.42,.62);if(max(abs(p.x),abs(p.y))>1.)continue;
  float n=fbm(p*2.4+f*9.)*.9+.35*length(p),b=mix(1.25,.18,smoothstep(.12,.95,ph))*1.;float viva=smoothstep(b,b-.03,n);if(n>b+.02)continue;
  float ro_=step(.5,h11(f*11.));vec3 ti=mix(vec3(.02),vec3(.62,.03,.03),ro_);vec2 m=p*vec2(1.,1.35);float pip=smoothstep(.03,.0,abs(m.x)+abs(m.y)-.42);vec2 k=abs(p)-vec2(.70,.74);pip=max(pip,smoothstep(.02,.0,abs(k.x)+abs(k.y)-.12));pip=max(pip,smoothstep(.02,.0,abs(max(abs(p.x)/.90,abs(p.y)/.93)-1.)-.012));
  vec3 al=mix(vec3(.74,.66,.52),ti,pip)*(1.-.92*smoothstep(b-.26,b-.03,n));vec3 P=ro+rd*t;c=al*(luzR(P)*.42+.05)+vec3(1.,.34,.05)*5.*smoothstep(.07,.0,abs(n-b+.015))*viva+vec3(1.,.4,.08)*.25*smoothstep(b-.35,b,n);tm=t;}
 for(int i=0;i<34;i++){float f=float(i),ph=fract(T*(.25+.3*h11(f))+h11(f*2.3));vec3 o=vec3((h11(f*4.1)-.5)*8.,.2+3.2*h11(f*8.7)+ph*.9+.2*sin(T*5.+f),mix(13.,.8,ph))-ro;float ta=dot(o,rd);if(ta>0.&&ta<tm){float d=length(o-rd*ta);c+=vec3(1.,.36,.07)*(1.-ph)*.00030*ta/(d*d+.00025*ta);}}}
vec3 camino(vec3 ro,vec3 rd){vec3 c;float tm=900.;
 if(rd.y<-.0004){float t=-ro.y/rd.y;c=suelo(ro,rd,min(t,900.));float hz=1.-exp(-t*.0075);vec3 h=normalize(vec3(rd.x,.012,rd.z));c=mix(c,mix(amanece(h)*.34,vec3(.012,.015,.028),.5*(1.-uHora))+uFlash*vec3(.05,.06,.1),hz);tm=t;}
 else c=cieloR(rd);
 if(uArena<.5){vec3 bru=mix(vec3(.010,.012,.022),vec3(.16,.08,.09),uHora);
  for(int i=26;i>=-3;i--){float z=(float(i)+.5)*13.-mod(uKm,13.),id=floor((z+uKm)/13.);if(z*sign(rd.z+1e-4)<-6.&&abs(rd.z)>.5)continue;
   for(int s=0;s<2;s++){float r=h21(vec2(id,float(s)+3.)),r2=h21(vec2(id,float(s)+41.)),lado=s==0?-1.:1.;vec3 b=vec3(eje(z)+lado*(6.5+17.*r*r),.0,z+r2*6.);float al=.45+1.25*r2;vec3 o=b-ro;vec2 e=normalize(rd.xz);float ta=dot(o.xz,e);if(ta<.6)continue;float x=o.x*e.y-o.z*e.x,y=ro.y+rd.y*ta/length(rd.xz);vec2 p=vec2(x/(al*1.3),y/al);if(abs(p.x)>1.||p.y>1.1||p.y<0.)continue;float tt=ta/length(rd.xz);if(tt>tm)continue;
    float f=length(p*vec2(1.,.95))+(fbm(p*5.+id)-.5)*.75;float k=smoothstep(.72,.62,f);vec3 P=ro+rd*tt;vec3 v=vec3(.115,.105,.060)*(.4+.9*vn(p*vec2(19.,23.)+id))*(.45+.7*p.y)*luzR(P);c=mix(c,mix(v,bru,1.-exp(-tt*.0085)),k);}
   if(mod(id,2.)<.5){float zz=z;for(int s=0;s<2;s++){float px=eje(zz)+(s==0?-4.75:4.75);vec3 o=vec3(px,0,zz)-ro;vec2 e=normalize(rd.xz);float ta=dot(o.xz,e);if(ta<.5)continue;float x=abs(o.x*e.y-o.z*e.x),y=ro.y+rd.y*ta/length(rd.xz),tt=ta/length(rd.xz);if(tt<tm+1.){float a=ta*.0010;vec3 P=vec3(px,.6,zz);c=mix(c,vec3(.50,.50,.47)*luzR(P)*.6,smoothstep(.045+a,.045,x)*step(y,.95)*step(0.,y));float fz=uFaro*exp(-zz/75.)*step(2.,zz)+uAtras*exp(-abs(zz)/14.)*.6;vec2 rf=vec2(x,y-.80);vec3 cr=s==0?vec3(1.,.62,.15):vec3(1.,.95,.85);c+=cr*fz*(smoothstep(.055+a,.03,length(rf))*2.4+.0010*ta/(dot(rf,rf)+.0016*ta)*.30);}}}
   if(mod(id,4.)<.5){vec3 o=vec3(eje(z)-9.5,0,z)-ro;vec2 e=normalize(rd.xz);float ta=dot(o.xz,e);if(ta>.8){float x=o.x*e.y-o.z*e.x,y=ro.y+rd.y*ta/length(rd.xz),tt=ta/length(rd.xz),a=ta*.0010;if(tt<tm+1.||y>0.){float k=smoothstep(.11+a,.11,abs(x))*step(y,8.3)*step(0.,y);float cr=abs(e.y);k=max(k,smoothstep(.08+a,.08,abs(y-7.6))*step(abs(x),1.25*cr+.1));k=max(k,smoothstep(.06+a,.06,abs(y-6.9))*step(abs(x),.85*cr+.1));vec3 P=vec3(o.x+ro.x,y,z);c=mix(c,mix(vec3(.060,.045,.035)*luzR(P)*.8,bru,1.-exp(-tt*.006)),k);}}}
  }
  for(int s=0;s<3;s++){float dx=float(s)*1.1-1.1,xp=-11.2+dx;if(rd.x<-.002){float t=(xp-ro.x)/rd.x;float z=ro.z+rd.z*t;xp=eje(z)-9.5+dx;t=(xp-ro.x)/rd.x;z=ro.z+rd.z*t;xp=eje(z)-9.5+dx;t=(xp-ro.x)/rd.x;if(t>0.&&t<170.){vec3 p=ro+rd*t;float f=fract((p.z+uKm-6.5)/52.)-.5,y=7.65-1.15*(1.-4.*f*f)*1.;float a=t*.0011/max(abs(rd.x),.25)*(.4+abs(rd.x));c=mix(c,bru*.6,smoothstep(.018+a,.0,abs(p.y-y))*.8*min(1.,.03/a+.25));}}}
 }
 if(uLet.w>0.){float t=(uLet.z-ro.z)/rd.z;if(t>0.&&t<tm+.01){vec3 p=ro+rd*t;vec2 q=p.xy-uLet.xy,u=q/vec2(uLet.w,uLet.w*${RAZON})+.5;vec3 k=textureLod(Ha,vec2(.5),7.).rgb;float px=t*.001,hh=uLet.w*${PV(".25", ".5")};
   for(int i=0;i<2;i++){float x=abs(q.x-(i==0?-1.:1.)*uLet.w*.36);c=mix(c,vec3(.02)+k*.25*exp(-abs(q.y+hh)*.5)+vec3(.05,.045,.035)*luzR(p)*.5,smoothstep(.09+px,.09,x)*step(p.y,uLet.y+hh)*step(0.,p.y));}
   for(int i=0;i<4;i++)c=mix(c,vec3(.018)+k*.22,smoothstep(.04+px,.04,abs(q.y-(float(i)-1.5)*hh*.56))*step(abs(q.x),uLet.w*.47)*.85);
   if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){vec3 a=textureLod(Ha,u,0.).rgb;c*=1.-.72*clamp(dot(a,vec3(.8)),0.,1.);c+=texture(Tx,u).rgb*1.7+a*a*.30+a*.03;}}}
 lobo(ro,rd,tm,c);cartas(ro,rd,tm,c);
 vec3 pf=ro+rd*6.;c+=uFaro*vec3(1.,.85,.65)*.010*exp(-abs(rd.y+.05)*9.)*step(0.,rd.z);
 return c;}
`;
P.camino = CINE + RUTA + `void main(){vec3 s=vec3(0);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2),float(i/2))*.5-.25;s+=min(camino(uRo,rayo((2.*(gl_FragCoord.xy+o)-R)/R.y)),vec3(9.));}O=vec4(s*.25,1);}`;
// Interior de un coche viejo de banca corrida. A: camino con la misma cámara; Bk: camino hacia atrás, para el retrovisor. uPlaca: letra en el parabrisas (x, y, ancho).
P.coche = CINE + `uniform float uHora,uKm,uPaso,uFoto,uVaho,uRetro;uniform vec3 uSobre;uniform vec3 uPlaca;
float caja(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float capsula(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,e=b-a;return length(q-e*clamp(dot(q,e)/dot(e,e),0.,1.))-r;}
vec3 foto(vec3 p){vec3 f=p-vec3(.34,.655,-.196);f.yz=mat2(.975,-.222,.222,.975)*f.yz;f.xy=mat2(.992,.124,-.124,.992)*f.xy;return f;}
float gMat;void u_(inout float d,float x,float m){if(x<d){d=x;gMat=m;}}
float mapa(vec3 p){float d=9.;gMat=0.;float ax=abs(p.x);
 // banca: asiento y respaldo con costuras y el hueco de quien ya no va
 if(p.z<.45&&p.y<1.25){float cost=.007*smoothstep(.10,.0,abs(fract(p.x*7.2)-.5)-.0)*1.;float hue=exp(-dot((p.xz-vec2(.38,-.02))/vec2(.20,.21),(p.xz-vec2(.38,-.02))/vec2(.20,.21)));
  float as=caja(p-vec3(0,.43+.012*sin(p.z*9.),.02),vec3(.72,.115,.31),.07)+cost*.8+hue*.030;vec3 r=p-vec3(0,.80,-.345);r.yz=mat2(.975,-.222,.222,.975)*r.yz;float hr=exp(-dot((p.xy-vec2(.38,.80))/vec2(.20,.22),(p.xy-vec2(.38,.80))/vec2(.20,.22)));float re=caja(r,vec3(.72,.33,.085),.06)+cost+hr*.022;u_(d,smin(as,re,.03)*.8,0.);
  float cin=max(abs(length(vec2(p.x-.74,(p.y-.86)*.55))-.13)-.0,abs(p.z+.24)-.022);cin=max(cin,-(p.x-.60));u_(d,max(cin-.003,p.y-1.2)*.55,6.);
  if(uFoto>.5){vec3 f=foto(p);u_(d,caja(f,vec3(.080,.096,.0025),.001)*.8,7.);}}
 // tablero, visera de instrumentos y cofre
 if(p.z>.12){float ta=caja(p-vec3(0,.80,.86),vec3(.80,.145,.30),.07);ta=smin(ta,caja(p-vec3(-.36,.945,.74),vec3(.215,.055,.13),.05),.06);ta=max(ta,-caja(p-vec3(-.36,.935,.60),vec3(.185,.036,.06),.02));ta=max(ta,-caja(p-vec3(.36,.80,.54),vec3(.24,.05,.02),.01)+.0);u_(d,ta*.85,1.);
  float co=caja(p-vec3(0,.74+.05*cos(p.x*1.9)-.018*(p.z-1.)*(p.z-1.),1.85),vec3(.80,.11,.85),.09);u_(d,co*.8,5.);
  vec3 v=p-vec3(-.36,.93,.44);v.yz=mat2(.90,-.436,.436,.90)*v.yz;vec2 o=vec2(length(v.xy)-.185,v.z);u_(d,length(o)-.0125,1.5);float ra=max(min(abs(v.y+.02)-.012,1.),abs(v.z)-.007);ra=max(ra,length(v.xy)-.18);u_(d,ra*.8,1.5);u_(d,length(v*vec3(1.,1.,1.6))-.045,2.);}
 // techo, postes, puertas
 float te=1.475-p.y+.05*ax*ax;te=max(te,p.z-.33);u_(d,te*.9,4.);vec3 q=vec3(ax,p.yz);u_(d,capsula(q,vec3(.775,.92,.90),vec3(.665,1.50,.30),.030)*.9,4.);u_(d,capsula(q,vec3(0,1.50,.315),vec3(.70,1.485,.30),.028),4.);
 float cu=p.z+max(p.y-.92,0.)*1.03,pu=max(max(.765-ax,ax-.80),cu-.90);float ven=caja(vec3(ax-.80,p.y-1.195,p.z-.10),vec3(.20,.265,.70),.05);ven=max(ven,cu-.83);pu=max(pu,-ven);u_(d,pu*.9,8.);u_(d,capsula(q,vec3(.755,.925,-.50),vec3(.755,.925,.80),.012),2.);
 u_(d,capsula(p,vec3(.74,.80,.30),vec3(.74,.80,.52),.013),2.);
 // retrovisor
 if(uRetro>.5){vec3 m=p-vec3(.0,1.365,.36);m.xz=mat2(.966,-.259,.259,.966)*m.xz;float mi=caja(m,vec3(.150,.040,.012),.012);u_(d,mi,m.z<-.006&&caja(m,vec3(.141,.032,.1),.01)<0.?3.:2.5);u_(d,capsula(p,vec3(0,1.39,.37),vec3(0,1.48,.33),.007),2.5);}
 return d;}
vec3 normal(vec3 p){vec2 e=vec2(.0009,0);float d=mapa(p);return normalize(vec3(mapa(p+e.xyy)-mapa(p-e.xyy),mapa(p+e.yxy)-mapa(p-e.yxy),mapa(p+e.yyx)-mapa(p-e.yyx)));}
float sombra(vec3 p,vec3 l){float s=1.,t=.015+.02*h21(gl_FragCoord.xy+T);for(int i=0;i<30;i++){float h=mapa(p+l*t);s=min(s,11.*h/t);t+=clamp(h,.012,.12);if(s<.01||t>1.8)break;}return clamp(s,0.,1.);}
vec3 paso(out float f){float k=fract(T/3.2+.35);f=uPaso*smoothstep(0.,.25,k)*smoothstep(.62,.42,k);return vec3(-2.6,1.55,mix(9.,-1.6,smoothstep(0.,.6,k)));}
vec3 letra(vec2 u,float b){if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return vec3(0);return textureLod(Tx,u,0.).rgb*b+textureLod(Ha,u,0.).rgb*.14;}
void main(){vec3 tot=vec3(0);vec2 u0=gl_FragCoord.xy/R;for(int a=0;a<3;a++){vec2 of=vec2(float(a)-1.,a==1?.33:-.17)*.33;vec2 uv=(2.*(gl_FragCoord.xy+of)-R)/R.y;vec3 ro=uRo,rd=rayo(uv);float t=0.;bool sale=true;vec3 p;
 for(int i=0;i<110;i++){p=ro+rd*t;float d=mapa(p);if(d<.0007*max(t,.5)){sale=false;break;}t+=d*.92;if(t>3.6||abs(p.x)>1.15)break;}
 vec3 c;if(sale){float vl=uVaho*step(.5,rd.x/max(length(rd.xz),.001));{vec3 w=ro+rd*((.80-ro.x)/rd.x);vl*=step(w.z+(w.y-.92)*1.03,.85);}vec2 q=u0+of/R;
  if(vl>.5){float tv=(.80-ro.x)/rd.x;vec3 w=ro+rd*tv;vec2 tu=${PV("vec2(1.-(w.z+.27)/.71,(w.y-.985)/.44)", "vec2(1.-(w.z+.135)/.44,(w.y-.985)/.44)")};vec3 l=letra(tu,1.);float le=max(l.r,max(l.g,l.b));
   float va=.74+.26*fbm(w.zy*9.+20.);va*=.55+.45*smoothstep(1.45,1.0,w.y);vec3 nit=textureLod(A,q,0.).rgb,emp=textureLod(A,q+(vn(w.zy*160.)-.5)*.004,4.5).rgb;float f;vec3 lp=paso(f);
   c=mix(nit,emp*.85+vec3(.018,.022,.036)+f*vec3(.10,.085,.06)+uFlash*.12,va);vec2 gg=w.zy*48.+30.,gi=floor(gg);vec2 gj=h22(gi);float got=step(.78,h21(gi+5.))*smoothstep(.10+.22*gj.y,.02,length(fract(gg)-.3-.4*gj));c+=got*emp*.35;c+=l*vec3(.92,.80,.64)*(.75+.4*uHora);}
  else{c=textureLod(A,q,uPlaca.z>0.?.6:0.).rgb;if(uPlaca.z>0.){vec2 tu=(uv-uPlaca.xy)/vec2(uPlaca.z,uPlaca.z*${RAZON})+.5;vec3 l=letra(tu,1.);l*=l*1.1;c=c*(1.-.45*clamp(textureLod(Ha,tu,0.).r*1.5,0.,1.)*step(abs(tu.x-.5),.5)*step(abs(tu.y-.5),.5))+l*.62+letra(tu+vec2(.004,-.012),.06)*vec3(.5,.8,1.);}
   float pol=smoothstep(.62,.95,vn(uv*140.))*smoothstep(.3,.8,fbm(uv*2.));c+=pol*.012*(1.+6.*uFlash+uHora*4.);}}
 else{mapa(p);float m=gMat;vec3 n=normal(p),alb=vec3(.05),em=vec3(0);float esp=.15,bri=30.;
  if(m<.5){alb=vec3(.26,.060,.045)*(.75+.35*fbm(p.xz*vec2(9.,9.)+p.yy*7.))*(.92+.12*vn(p.xy*130.+p.zz*90.));esp=.30;bri=22.;}else if(m<1.2){alb=vec3(.040,.036,.036)*(.85+.3*vn(p.xz*170.));esp=.16;bri=16.;}else if(m<1.7){alb=vec3(.030,.024,.022);esp=.5;bri=40.;}else if(m<2.2){alb=vec3(.20);esp=1.6;bri=70.;}else if(m<2.7){alb=vec3(.02);esp=.4;}else if(m<4.5&&m>3.5){alb=vec3(.10,.085,.075)*(.8+.3*vn(p.xz*90.));esp=.0;}else if(m<5.5&&m>4.5){alb=vec3(.020,.022,.030);esp=.8;bri=90.;}else if(m<6.5&&m>5.5){alb=vec3(.09,.085,.08);}
  else if(m>6.5&&m<7.5){vec3 f=foto(p);alb=vec3(.80,.76,.68);vec2 g=vec2(-f.x,f.y-.014)/.066;if(max(abs(g.x),abs(g.y))<1.&&n.z>.5){float so=length(g-vec2(.1,.05));alb=mix(vec3(.95,.45,.16),vec3(.30,.16,.28),smoothstep(-.1,1.,g.y));alb=mix(vec3(1.,.85,.5),alb,smoothstep(.20,.26,so));alb=mix(vec3(.05,.03,.04),alb,smoothstep(-.32,-.28,g.y+.05*sin(g.x*5.)));for(int i=0;i<2;i++){vec2 h=g-vec2(i==0?-.22:-.05,-.22);alb=mix(vec3(.03,.02,.03),alb,smoothstep(.0,.03,min(length(h-vec2(0,.23))-.055,max(abs(h.x)-.055,abs(h.y+.02)-.18))));}}esp=.25;}
  else if(m>7.5){alb=vec3(.17,.045,.036)*(.8+.25*vn(p.zy*110.));esp=.18;}
  float f;vec3 lp=paso(f),L=lp-p;L/=length(L);float sh=f>.01?sombra(p+n*.004,L):0.;vec3 luz=vec3(1.,.80,.55)*f*1.5*max(dot(n,L),0.)*sh;vec3 hv=normalize(L-rd);vec3 sp=vec3(1.,.8,.55)*f*sh*pow(max(dot(n,hv),0.),bri)*esp;
  // cielo por el parabrisas, luz del tablero y de la letra
  vec3 S=normalize(vec3(.30,.36,.88));float ss=sombra(p+n*.004,S);vec3 ci=mix(vec3(.075,.100,.19),vec3(1.25,.55,.26),smoothstep(.1,1.,uHora))+uFlash*vec3(1.8,2.1,3.);luz+=ci*max(dot(n,S),0.)*ss;sp+=ci*ss*pow(max(dot(n,normalize(S-rd)),0.),bri)*esp*.8;
  vec3 V=vec3(.8,1.25,.1)-p;float vd=dot(V,V);V/=sqrt(vd);luz+=ci*.22*max(dot(n,V),0.)/(.35+vd);
  vec3 I=vec3(-.36,1.0,.50)-p;float id=dot(I,I);luz+=vec3(.20,.75,.55)*.016*max(dot(n,I/sqrt(id)),0.)/(.02+id);
  if(uSobre.z>0.&&n.z>.25){vec2 tu=vec2(.5-(p.x-uSobre.x)/uSobre.z,.5+(p.y-uSobre.y)/(uSobre.z*${RAZON}));if(tu.x>0.&&tu.x<1.&&tu.y>0.&&tu.y<1.){vec3 k=textureLod(Tx,tu,.6).rgb;luz+=k*k*3.6*n.z+textureLod(Ha,tu,0.).rgb*.22;em+=k*k*.10;}}
  vec3 hl=textureLod(Ha,vec2(.5),7.).rgb;vec3 D=(uVaho>.5?vec3(.75,1.15,.1):vec3(0.,1.15,1.1))-p;float dd=dot(D,D);luz+=hl*1.5*max(dot(n,D/sqrt(dd)),0.)/(.3+dd);sp+=hl*pow(max(dot(n,normalize(D/sqrt(dd)-rd)),0.),bri)*esp*1.2;
  float ao=clamp(mapa(p+n*.05)/.05,0.,1.)*.6+.4*clamp(mapa(p+n*.16)/.16,0.,1.);luz+=(vec3(.012,.014,.022)+ci*.045)*ao;
  c=alb*luz*2.2+sp*.55;
  if(m<1.2&&m>.8&&p.z<.70&&p.y>.90&&abs(p.x+.36)<.19){vec2 g=vec2(p.x+.36,p.y-.935);for(int i=0;i<2;i++){vec2 h=g-vec2(i==0?-.085:.085,0);float r=length(h*vec2(1.,1.9)),an=atan(h.y*1.9,h.x);float ma=smoothstep(.004,.0,abs(r-.056))*step(.5,fract(an*3.82));em+=vec3(.25,.95,.70)*(ma*.55+.10*smoothstep(.07,.0,r));float ag=i==0?2.4-.25*sin(T*.6):1.1+.05*sin(T*7.);em+=vec3(1.,.25,.08)*smoothstep(.003,.0,abs(dot(h*vec2(1.,1.9),vec2(sin(ag),-cos(ag)))))*step(0.,dot(h,vec2(cos(ag),sin(ag))))*step(r,.050);}}
  if(m>2.7&&m<3.3){vec3 q=p-vec3(.0,1.365,.36);q.xz=mat2(.966,-.259,.259,.966)*q.xz;vec2 mu=vec2(.5-q.x/.300,.5+q.y/.300*1.7778);em=textureLod(Bk,mu,0.).rgb*vec3(.93,.98,1.02)*1.15;c=vec3(0);}
  if(m>4.5&&m<5.5){vec3 r=reflect(rd,n);c+=ci*.30*pow(1.-clamp(dot(-rd,n),0.,1.),3.)+hl*.25*pow(1.-clamp(dot(-rd,n),0.,1.),2.);}
  c+=em;}
 tot+=min(c,vec3(8.));}O=vec4(tot/3.,1);}`;
P.brillo = CINE + `void main(){vec2 u=gl_FragCoord.xy/R;vec3 c=textureLod(A,u,2.).rgb;float l=max(c.r,max(c.g,c.b));O=vec4(c*smoothstep(.55,1.6,l),1);}`;
P.gauss = CINE + `uniform vec2 uD;void main(){vec2 u=gl_FragCoord.xy/R;vec3 s=vec3(0);float w=0.;for(int i=-12;i<=12;i++){float k=exp(-float(i*i)/56.);s+=texture(A,u+uD*float(i)/R).rgb*k;w+=k;}O=vec4(s/w,1);}`;
P.final = CINE + `uniform float uExp,uLluvia;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 u=gl_FragCoord.xy/R,d=u-.5;float k=dot(d,d)*.006;vec3 c=vec3(texture(A,u+d*k).r,texture(A,u).g,texture(A,u-d*k).b);c+=texture(Bk,u).rgb*.55+texture(Ha,u).rgb*.50;for(int i=0;i<4;i++){float f=float(i);vec2 q=(u-.5)*vec2(R.x/R.y,1.)*(5.+f*4.);q.x+=q.y*.09;vec2 g=vec2(q.x*7.,q.y*.55+T*(6.5+f*1.6)+h11(floor(q.x*7.)+f*31.)*9.);float k=h21(floor(g)+f*13.);vec2 z=fract(g);c+=uLluvia*step(.80,k)*smoothstep(.10,.0,abs(z.x-.5))*smoothstep(0.,.3,z.y)*smoothstep(.75,.3,z.y)*(vec3(.03,.034,.045)+c*.35+uFlash*.12);}c*=uExp;c*=1.-.75*smoothstep(.25,.95,length(d*vec2(1.05,1.15))*1.25);c=aces(c);c=pow(c,vec3(1./2.2));
 c=mix(c,c*c*(3.-2.*c),.35);float l=dot(c,vec3(.3,.6,.1));c+=(h21(floor(gl_FragCoord.xy)+floor(T*12.)*7.)-.5)*.022*(1.-l);O=vec4(c,1);}`;


const M3 = motor(P), F3 = { ciudad: M3.destino(W, H, true), bokeh: M3.destino(W / 2, H / 2, true), escena: M3.destino(W, H, true), b1: M3.destino(W / 4, H / 4), b2: M3.destino(W / 4, H / 4), c1: M3.destino(W / 16, H / 16), c2: M3.destino(W / 16, H / 16) };
const TT = M3.textura(), TH = M3.textura(), LX = ALTO ? 1536 : 2048, LY = ALTO ? 1536 : 1024, HY = LY * 256 / LX, letra3 = lienzo(LX, LY), halo3 = lienzo(256, HY);
const COLOR = { clave: "#ff2f62", frio: "#8fd8ff", luz: "#ffb08a", ...(typeof COLORES === "undefined" ? {} : COLORES) };
const MODO = {
  cuarto: { fuente: "700 200px Oswald", pon(c, w, x, y, an, i, t) { const d = t - w[1]; c.globalAlpha = clamp((d + .02) / .1); c.fillStyle = w[3] ? COLOR.clave : COLOR.luz; c.fillText(w[0], x, y); } },
  ciudad: { fuente: "700 200px Nunito", pon(c, w, x, y, an, i, t) { const d = t - w[1]; if (d < -.02) return; const f = d < .28 ? [1, .15, .9, .3, 1, .6, 1][Math.floor(max(0, d) / .04) % 7] : .93 + .07 * sin(t * 40 + i);
    c.globalAlpha = clamp(f); c.strokeStyle = w[3] ? COLOR.frio : COLOR.clave; c.lineWidth = 11; c.strokeText(w[0], x, y); c.strokeStyle = "#fff"; c.globalAlpha *= .75; c.lineWidth = 3.5; c.strokeText(w[0], x, y); } },
  vidrio: { fuente: "200px Mano", alto: 235, espacio: 50, mayus: false, pon(c, w, x, y, an, i, t) { const d = t - w[1], dura = clamp((w[2] - w[1]) * .8, .2, .85); if (d < 0) return; const yy = y + sin(i * 3) * 7;
    c.save(); c.beginPath(); c.rect(x - 30, y - 230, (an + 60) * clamp(d / dura), 330); c.clip(); c.fillStyle = c.strokeStyle = "#fff"; c.lineWidth = 7; c.fillText(w[0], x, yy); c.strokeText(w[0], x, yy); c.restore();
    for (let q = 0; q < 3; q++) { const s = rnd(i * 31 + q), edad = d - dura * s - .35; if (edad > 0) { const gx = x + an * (.12 + .76 * s), l = min(150, edad * (22 + 40 * rnd(q + i * 3))); c.lineWidth = 5; c.strokeStyle = "rgba(255,255,255,.75)"; c.beginPath(); c.moveTo(gx, y + 2); c.lineTo(gx + 2, y + l); c.stroke(); c.beginPath(); c.arc(gx + 2, y + l, 6.5, 0, 7); c.fillStyle = "#fff"; c.fill(); } } } } };
const luzLetra = (c, w, x, y, an, i, t) => { const d = t - w[1]; if (d < -.02) return; c.globalAlpha = clamp((d + .02) / .12) * (.94 + .06 * sin(t * 31 + i)); c.fillStyle = w[3] ? COLOR.clave : COLOR.luz; c.fillText(w[0], x, y); };
MODO.camino = MODO.ciudad; MODO.coche = MODO.espejo = { fuente: "700 200px Oswald", pon: luzLetra }; MODO.asiento = MODO.vidrio;
MODO.banca = { fuente: "700 200px Oswald", pon(c, w, x, y, an, i, t) { const d = t - w[1]; if (d < -.02) return; c.globalAlpha = clamp((d + .02) / .12) * (w[3] ? 1 : .66); c.fillStyle = w[3] ? "#fff" : COLOR.luz; c.fillText(w[0], x, y); } };
// Cámara de cada escena según el avance k de la toma (0 a 1).
const CAMARA = {
  cuarto: k => ({ uRo: [-2.35 + k * .42, 1.42 - k * .06, -1.75 + k * .75], uLook: [.30 + k * .1, 1.36, 4.4], uF: 2.02 }),
  vidrio: k => ({ uF: 1 + k * .13 }),
  ciudad: k => ({ uRo: [-5 + k * 9, 3.4 + k * .6, -22 + k * 11], uLook: [k * 2, 21, 58], uF: 1.5 }),
  camino: k => ({ uRo: [0, 1.5 + k * .25, 0], uLook: [0, 2.9, 12], uF: 1.45 }),
  coche: k => ({ uRo: [-.30 + k * .05, 1.17, -.30 + k * .12], uLook: [-.10, 1.16, 2], uF: 1.25 }),
  asiento: k => ({ uRo: [-.55 + k * .08, 1.19, .06 + k * .05], uLook: [.75, 1.09, .06], uF: 2.0 }),
  banca: k => ({ uRo: [.20 - k * .06, 1.13 + k * .03, .60 - k * .10], uLook: [.13, .84, -.4], uF: 1.35 }),
  espejo: k => ({ uRo: [-.20, 1.27, -.36 + k * .07], uLook: [-.005, 1.30, .36], uF: 3.3 }) };
// En vertical el cuadro ve menos a los lados y más arriba y abajo: otra cámara para que quepan la letra y el lugar.
const CAMARA_ALTA = {
  cuarto: k => ({ uRo: [-1.55 + k * .3, 1.42 - k * .06, -1.75 + k * .75], uLook: [-.90 + k * .08, 1.28, 4.4], uF: 2.7 }),
  vidrio: k => ({ uF: 1 + k * .08 }),
  ciudad: k => ({ uRo: [-3 + k * 5, 3.4 + k * .6, -22 + k * 11], uLook: [k * 1.5, 24, 58], uF: 1.5 }),
  camino: k => ({ uRo: [0, 1.5 + k * .25, 0], uLook: [0, 2.9, 12], uF: 1.45 }),
  coche: k => ({ uRo: [-.22 + k * .05, 1.17, -.30 + k * .12], uLook: [-.12, 1.12, 2], uF: 1.75 }),
  asiento: k => ({ uRo: [-.55 + k * .08, 1.19, .08 + k * .03], uLook: [.75, 1.06, .085], uF: 2.4 }),
  banca: k => ({ uRo: [.16 - k * .04, 1.13 + k * .03, .60 - k * .10], uLook: [.11, .76, -.4], uF: 1.45 }),
  espejo: k => ({ uRo: [-.16, 1.27, -.36 + k * .05], uLook: [-.005, 1.23, .36], uF: 2.35 }) };
const EN_RUTA = ["camino", "coche", "asiento", "banca", "espejo"];
const vaDe = (x, k) => Array.isArray(x) ? x[0] + (x[1] - x[0]) * k : x;
const LUZ = { cuarto: 2.0, vidrio: 1.25, ciudad: 1.3, camino: 1.5, coche: 1.6, asiento: 1.9, banca: 1.9, espejo: 1.6 };
const rotulo = (o, t) => { const w = (o.titulo || []).filter(x => t >= x[1] - .2 && t < x[2]); return w.length ? { a: min(...w.map(x => x[1])), z: max(...w.map(x => x[2])), w } : null; };
// Opciones de una toma en carretera: vel (m/s), hora [de, a], lobo [distancia de, a, lado], cartas, arena, foto, paso (faros que cruzan), letra [x, y, ancho].
function ruta(t, k, o, n, f, base, tx, cam) {
  const { pasa } = M3, vel = o.vel ?? (n === "camino" ? 7 : 24), km = 300 + o.a * 41 + vel * (t - o.a), v = min(1, vel / 24);
  const tiembla = [(sin(t * 23) + sin(t * 37.3)) * .0009 * v, (sin(t * 29.7) + sin(t * 17.1) * 1.6) * .0011 * v];
  const uRo = [cam.uRo[0] + tiembla[0], cam.uRo[1] + tiembla[1], cam.uRo[2]], L = o.lobo, fuerza = L ? clamp((t - o.a) / .8) : 0, lejos = L ? vaDe(L, k) : 9;
  const b = { ...base, uKm: km, uHora: vaDe(o.hora ?? 0, k), uArena: o.arena ? 1 : 0, uCartas: o.cartas ? 1 : 0, uFaro: o.faros ?? 1, uAtras: 0, uLet: [0, 0, 0, 0], uLobo: [0, 0, 0], uLobo4: 0 };
  const adelante = n === "espejo" ? {} : { uLobo: [L?.[2] ?? 2.6, .98 + .03 * sin(t * 7) * v, lejos], uLobo4: fuerza };
  if (n === "camino") { const s = f || LETRA.find(l => l.a > t && l.a < o.z), fin = s && min(s.z, s.w[s.w.length - 1][2] + .5), z = s ? 10 + vel * max(0, fin - t) : 0;
    pasa("camino", F3.escena, { ...b, ...cam, uRo, ...adelante, uLet: s ? [o.letra?.[0] ?? 0, o.letra?.[1] ?? (ALTO ? 5.7 : 5.3), z, o.letra?.[2] ?? (ALTO ? 7.2 : 17)] : [0, 0, 0, 0] }, tx); return; }
  pasa("camino", F3.ciudad, { ...b, ...cam, uRo, ...adelante, ...(n === "banca" ? { uFaro: 0, uAtras: 1, uLobo: [L?.[2] ?? .5, 1, -2.4 - lejos] } : {}) }, tx);
  pasa("camino", F3.bokeh, { ...b, uRo: [0, 1.25, -2.4], uLook: [0, 1.02, -9], uF: 1.75, uFaro: 0, uAtras: 1, uCartas: 0, uFlash: base.uFlash * .6, uLobo: [L?.[2] ?? .5, .98 + .04 * sin(t * 7) * v, -2.4 - lejos], uLobo4: n === "espejo" ? fuerza : 0 }, tx);
  const placa = o.letra || (ALTO ? n === "espejo" ? [0, .03, 1.04] : [0, .30, 1.0] : n === "espejo" ? [.05, -.27, 1.65] : [.14, .24, 1.78]);
  pasa("coche", F3.escena, { ...base, ...cam, uRo, uKm: km, uHora: b.uHora, uPaso: o.paso ?? .8, uFoto: o.foto ? 1 : 0, uVaho: n === "asiento" ? 1 : 0, uRetro: n === "espejo" || (n === "coche" && o.retro) ? 1 : 0, uSobre: n === "banca" ? (ALTO ? o.foto ? [.10, .95, .46] : [.11, .84, .62] : o.foto ? [-.13, .89, .96] : [.10, .84, 1.12]) : [0, 0, 0], uPlaca: n === "asiento" || n === "banca" ? [0, 0, 0] : placa }, { ...tx, A: F3.ciudad, Bk: F3.bokeh });
}
function dibuja(t) {
  const o = toma(t), k = avance(t, o), n = o.escena, modo = MODO[n]; if (!modo) throw new Error(`Cine 3D no tiene la escena ${n}`);
  let flash = 0, seed = 1; (o.rayos || []).forEach((r, i) => { const [a, f] = Array.isArray(r) ? r : [r, 1], d = t - a; if (d >= 0 && d < 1.2) { const v = f * Math.exp(-d * 5.5) * (.7 + .3 * cos(d * 70)); if (v > flash) { flash = v; seed = i + 2; } } });
  const f = frase(t) || rotulo(o, t); compone(letra3, f, LX, LY, { ...modo, ...(ALTO && n === "espejo" ? { cielo: .44 } : {}), pon: (...a) => modo.pon(...a, t) });
  halo3.globalCompositeOperation = "source-over"; halo3.filter = "blur(5px)"; halo3.fillStyle = "#000"; halo3.fillRect(-20, -20, 300, HY + 52); halo3.drawImage(letra3.canvas, 0, 0, 256, HY); halo3.globalCompositeOperation = "lighter"; halo3.filter = "blur(14px)"; halo3.drawImage(letra3.canvas, 0, 0, 256, HY); halo3.filter = "none";
  M3.sube(TT, letra3); M3.sube(TH, halo3);
  const base = { T: t, uFlash: flash, uSeed: seed }, tx = { Tx: TT, Ha: TH }, cam = (o.camara || (ALTO ? CAMARA_ALTA : CAMARA)[n])(k), { pasa } = M3;
  if (n === "ciudad") pasa("ciudad", F3.escena, { ...base, ...cam, uLetras: 1 }, tx);
  else if (EN_RUTA.includes(n)) ruta(t, k, o, n, f, base, tx, cam);
  else { pasa("ciudad", F3.ciudad, { ...base, uRo: [-8 + k * 7, 40, -62], uLook: [6 + k * 5, 34, 100], uF: n === "vidrio" ? 2.5 + k * .25 : 2.1, uLetras: 0 }, tx); pasa("bokeh", F3.bokeh, { ...base, uRad: n === "vidrio" ? .030 : .034 }, { A: F3.ciudad });
    pasa(n, F3.escena, { ...base, ...cam }, { ...tx, A: F3.ciudad, Bk: F3.bokeh }); }
  pasa("brillo", F3.b1, base, { A: F3.escena }); pasa("gauss", F3.b2, { uD: [1, 0] }, { A: F3.b1 }); pasa("gauss", F3.b1, { uD: [0, 1] }, { A: F3.b2 }); pasa("gauss", F3.c1, { uD: [1, 0] }, { A: F3.b1 }); pasa("gauss", F3.c2, { uD: [0, 1] }, { A: F3.c1 });
  pasa("final", null, { ...base, uLluvia: n === "ciudad" ? 1 : 0, uExp: vaDe(o.luz ?? LUZ[n], k) }, { A: F3.escena, Bk: F3.b1, Ha: F3.c2 });
  g.drawImage(M3.canvas, 0, 0); if (ALTO) return; const b = Math.round(H * .111); g.fillStyle = "#000"; g.fillRect(0, 0, W, b); g.fillRect(0, H - b, W, b);
}
