// Cine 3D: trazado de rayos. Sin personajes: la historia se cuenta con lugares, luz y ausencias. Escenas: cuarto, vidrio, ciudad.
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
vec3 letrero(vec2 p){vec2 u=vec2(p.x/104.+.5,(p.y-9.)/52.);if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return vec3(0);vec3 k=textureLod(Tx,u,0.).rgb,a=textureLod(Ha,u,0.).rgb;return k*1.7+a*a*.35;}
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
 float cruz=smoothstep(.007,.016,abs(u.x-.5))*smoothstep(.01,.022,abs(u.y-.575));cruz=mix(1.,cruz,.45);vec2 v=vec2(u.x*1.17,(u.y-.5)*1.1+.5);vec3 l=mix(textureLod(Tx,v,0.).rgb,textureLod(Ha,v,0.).rgb*1.2,borroso);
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
 vec2 tu=vec2((w.x-.10)/3.0+.5,w.y/1.5+.5);float le=0.,bor=0.;vec2 ng=vec2(0);if(tu.x>0.&&tu.x<1.&&tu.y>0.&&tu.y<1.){le=texture(Tx,tu).r;vec2 q=vec2(.0016,0);ng=vec2(texture(Tx,tu+q).r-texture(Tx,tu-q).r,texture(Tx,tu+q.yx*2.).r-texture(Tx,tu-q.yx*2.).r);bor=length(ng);}
 float claro=clamp(max(a.y,le),0.,1.);float vaho=(.80+.20*fbm(w*5.))*(1.-.35*smoothstep(.5,1.9,length(uv)))*(1.-claro);vaho*=mix(.72,1.,uLetrasB_);
 vec2 pos=u+n*.16-ng*.018;vec3 nit=mix(textureLod(Bk,pos,0.).rgb,textureLod(A,pos,1.2).rgb,le*.35);vec3 emp0=textureLod(Bk,u+(vn(w*90.)-.5)*.004,4.6).rgb*1.05+textureLod(Bk,u,6.).rgb*.35;
 vec3 emp=mix(vec3(dot(emp0,vec3(.33))),emp0,.55);float gr=.93+.07*vn(w*420.);nit=mix(vec3(dot(nit,vec3(.3,.5,.2))),nit,.5)*vec3(.62,.92,1.32)*mix(1.,.6,le);vec3 c=mix(nit*1.0,(emp*.60+vec3(.085,.10,.135)+uFlash*vec3(.35,.42,.6))*gr,vaho);c+=bor*le*vec3(.05,.06,.08)+max(dot(normalize(vec3(-n*3.,1.)),normalize(vec3(-.4,.7,.6)))-.86,0.)*a.x*vec3(.6,.75,1.)*.9;
 float mx=smoothstep(.10,.0,abs(uv.x+1.72)-.075),my=smoothstep(.12,.0,abs(uv.y-1.12)-.08);c*=1.-.94*max(mx,my);O=vec4(max(c,0.),1);}`.replace("uLetrasB_", "1.");
P.brillo = CINE + `void main(){vec2 u=gl_FragCoord.xy/R;vec3 c=textureLod(A,u,2.).rgb;float l=max(c.r,max(c.g,c.b));O=vec4(c*smoothstep(.55,1.6,l),1);}`;
P.gauss = CINE + `uniform vec2 uD;void main(){vec2 u=gl_FragCoord.xy/R;vec3 s=vec3(0);float w=0.;for(int i=-12;i<=12;i++){float k=exp(-float(i*i)/56.);s+=texture(A,u+uD*float(i)/R).rgb*k;w+=k;}O=vec4(s/w,1);}`;
P.final = CINE + `uniform float uExp,uLluvia;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 u=gl_FragCoord.xy/R,d=u-.5;float k=dot(d,d)*.006;vec3 c=vec3(texture(A,u+d*k).r,texture(A,u).g,texture(A,u-d*k).b);c+=texture(Bk,u).rgb*.55+texture(Ha,u).rgb*.50;for(int i=0;i<4;i++){float f=float(i);vec2 q=(u-.5)*vec2(R.x/R.y,1.)*(5.+f*4.);q.x+=q.y*.09;vec2 g=vec2(q.x*7.,q.y*.55+T*(6.5+f*1.6)+h11(floor(q.x*7.)+f*31.)*9.);float k=h21(floor(g)+f*13.);vec2 z=fract(g);c+=uLluvia*step(.80,k)*smoothstep(.10,.0,abs(z.x-.5))*smoothstep(0.,.3,z.y)*smoothstep(.75,.3,z.y)*(vec3(.03,.034,.045)+c*.35+uFlash*.12);}c*=uExp;c*=1.-.75*smoothstep(.25,.95,length(d*vec2(1.05,1.15))*1.25);c=aces(c);c=pow(c,vec3(1./2.2));
 c=mix(c,c*c*(3.-2.*c),.35);float l=dot(c,vec3(.3,.6,.1));c+=(h21(floor(gl_FragCoord.xy)+floor(T*12.)*7.)-.5)*.022*(1.-l);O=vec4(c,1);}`;


const M3 = motor(P), F3 = { ciudad: M3.destino(W, H, true), bokeh: M3.destino(W / 2, H / 2, true), escena: M3.destino(W, H, true), b1: M3.destino(W / 4, H / 4), b2: M3.destino(W / 4, H / 4), c1: M3.destino(W / 16, H / 16), c2: M3.destino(W / 16, H / 16) };
const TT = M3.textura(), TH = M3.textura(), letra3 = lienzo(2048, 1024), halo3 = lienzo(256, 128);
const COLOR = { clave: "#ff2f62", frio: "#8fd8ff", luz: "#ffb08a", ...(typeof COLORES === "undefined" ? {} : COLORES) };
const MODO = {
  cuarto: { fuente: "700 200px Oswald", pon(c, w, x, y, an, i, t) { const d = t - w[1]; c.globalAlpha = clamp((d + .02) / .1); c.fillStyle = w[3] ? COLOR.clave : COLOR.luz; c.fillText(w[0], x, y); } },
  ciudad: { fuente: "700 200px Nunito", pon(c, w, x, y, an, i, t) { const d = t - w[1]; if (d < -.02) return; const f = d < .28 ? [1, .15, .9, .3, 1, .6, 1][Math.floor(max(0, d) / .04) % 7] : .93 + .07 * sin(t * 40 + i);
    c.globalAlpha = clamp(f); c.strokeStyle = w[3] ? COLOR.frio : COLOR.clave; c.lineWidth = 11; c.strokeText(w[0], x, y); c.strokeStyle = "#fff"; c.globalAlpha *= .75; c.lineWidth = 3.5; c.strokeText(w[0], x, y); } },
  vidrio: { fuente: "200px Mano", alto: 235, espacio: 50, mayus: false, pon(c, w, x, y, an, i, t) { const d = t - w[1], dura = clamp((w[2] - w[1]) * .8, .2, .85); if (d < 0) return; const yy = y + sin(i * 3) * 7;
    c.save(); c.beginPath(); c.rect(x - 30, y - 230, (an + 60) * clamp(d / dura), 330); c.clip(); c.fillStyle = c.strokeStyle = "#fff"; c.lineWidth = 7; c.fillText(w[0], x, yy); c.strokeText(w[0], x, yy); c.restore();
    for (let q = 0; q < 3; q++) { const s = rnd(i * 31 + q), edad = d - dura * s - .35; if (edad > 0) { const gx = x + an * (.12 + .76 * s), l = min(150, edad * (22 + 40 * rnd(q + i * 3))); c.lineWidth = 5; c.strokeStyle = "rgba(255,255,255,.75)"; c.beginPath(); c.moveTo(gx, y + 2); c.lineTo(gx + 2, y + l); c.stroke(); c.beginPath(); c.arc(gx + 2, y + l, 6.5, 0, 7); c.fillStyle = "#fff"; c.fill(); } } } } };
// Cámara de cada escena según el avance k de la toma (0 a 1).
const CAMARA = {
  cuarto: k => ({ uRo: [-2.35 + k * .42, 1.42 - k * .06, -1.75 + k * .75], uLook: [.30 + k * .1, 1.36, 4.4], uF: 2.02 }),
  vidrio: k => ({ uF: 1 + k * .13 }),
  ciudad: k => ({ uRo: [-5 + k * 9, 3.4 + k * .6, -22 + k * 11], uLook: [k * 2, 21, 58], uF: 1.5 }) };
const LUZ = { cuarto: 2.0, vidrio: 1.25, ciudad: 1.3 };
function dibuja(t) {
  const o = toma(t), k = avance(t, o), n = o.escena, modo = MODO[n]; if (!modo) throw new Error(`Cine 3D no tiene la escena ${n}`);
  let flash = 0, seed = 1; (o.rayos || []).forEach((r, i) => { const [a, f] = Array.isArray(r) ? r : [r, 1], d = t - a; if (d >= 0 && d < 1.2) { const v = f * Math.exp(-d * 5.5) * (.7 + .3 * cos(d * 70)); if (v > flash) { flash = v; seed = i + 2; } } });
  compone(letra3, frase(t), 2048, 1024, { ...modo, pon: (...a) => modo.pon(...a, t) });
  halo3.globalCompositeOperation = "source-over"; halo3.filter = "blur(5px)"; halo3.fillStyle = "#000"; halo3.fillRect(-20, -20, 300, 180); halo3.drawImage(letra3.canvas, 0, 0, 256, 128); halo3.globalCompositeOperation = "lighter"; halo3.filter = "blur(14px)"; halo3.drawImage(letra3.canvas, 0, 0, 256, 128); halo3.filter = "none";
  M3.sube(TT, letra3); M3.sube(TH, halo3);
  const base = { T: t, uFlash: flash, uSeed: seed }, tx = { Tx: TT, Ha: TH }, cam = (o.camara || CAMARA[n])(k), { pasa } = M3;
  if (n === "ciudad") pasa("ciudad", F3.escena, { ...base, ...cam, uLetras: 1 }, tx);
  else { pasa("ciudad", F3.ciudad, { ...base, uRo: [-8 + k * 7, 40, -62], uLook: [6 + k * 5, 34, 100], uF: n === "vidrio" ? 2.5 + k * .25 : 2.1, uLetras: 0 }, tx); pasa("bokeh", F3.bokeh, { ...base, uRad: n === "vidrio" ? .030 : .034 }, { A: F3.ciudad });
    pasa(n, F3.escena, { ...base, ...cam }, { ...tx, A: F3.ciudad, Bk: F3.bokeh }); }
  pasa("brillo", F3.b1, base, { A: F3.escena }); pasa("gauss", F3.b2, { uD: [1, 0] }, { A: F3.b1 }); pasa("gauss", F3.b1, { uD: [0, 1] }, { A: F3.b2 }); pasa("gauss", F3.c1, { uD: [1, 0] }, { A: F3.b1 }); pasa("gauss", F3.c2, { uD: [0, 1] }, { A: F3.c1 });
  pasa("final", null, { ...base, uLluvia: n === "ciudad" ? 1 : 0, uExp: o.luz || LUZ[n] }, { A: F3.escena, Bk: F3.b1, Ha: F3.c2 });
  g.drawImage(M3.canvas, 0, 0); const b = Math.round(H * .111); g.fillStyle = "#000"; g.fillRect(0, 0, W, b); g.fillRect(0, H - b, W, b);
}
