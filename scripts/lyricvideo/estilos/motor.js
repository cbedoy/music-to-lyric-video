// Motor de los estilos. LETRA = [{ a, z, s: sección, w: [[palabra, inicio, fin, clave], ...] }]; TOMAS = [{ a, z, escena, ...ajustes }].
const frase = t => LETRA.find(l => t >= l.a && t < l.z);
const toma = t => TOMAS.find(o => t >= o.a && t < o.z) || TOMAS[t < TOMAS[0].a ? 0 : TOMAS.length - 1];
const avance = (t, o) => clamp((t - o.a) / (o.z - o.a));
const limpia = s => s.replace(/^[.,;:"“”«»]+|[.,;:"“”«»]+$/g, "") || s;
const escena = t => ({ t });
// Reparte las palabras en n renglones parejos, sin cambiar su orden.
function renglones(w, n = clamp(Math.ceil(w.reduce((s, x) => s + x[0].length + 1, 0) / 13), 1, 3)) {
  n = min(n, w.length); let mejor = null;
  const prueba = (i, filas) => { if (filas.length === n - 1) { const f = [...filas, w.slice(i)], c = f.map(r => r.reduce((s, x) => s + x[0].length + 1, 0)), peor = max(...c) * 10 - min(...c); if (!mejor || peor < mejor[0]) mejor = [peor, f]; return; }
    for (let k = i + 1; k <= w.length - (n - 1 - filas.length); k++) prueba(k, [...filas, w.slice(i, k)]); };
  prueba(0, []); return mejor[1];
}
// Pinta la frase en un lienzo de texto; pon(c, palabra, x, y, ancho, i) dibuja cada palabra ya colocada. alto: renglón de una letra de 200 px.
function compone(c, f, X, Y, { fuente, alto = 215, espacio = 56, mayus = true, tope = 2.1, pon }) {
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = "source-over"; c.globalAlpha = 1; c.fillStyle = "#000"; c.fillRect(0, 0, X, Y); if (!f) return;
  c.font = fuente; c.textBaseline = "alphabetic"; c.lineJoin = c.lineCap = "round"; let i = 0;
  const filas = renglones(f.w.map(w => [mayus ? limpia(w[0]).toUpperCase() : limpia(w[0]), ...w.slice(1)])), anchos = filas.map(r => r.reduce((s, w) => s + c.measureText(w[0]).width + espacio, -espacio));
  const esc = min(X * .9 / max(...anchos), Y * .86 / (alto * filas.length), tope);
  filas.forEach((r, k) => { let x = -anchos[k] / 2; const y = (k - (filas.length - 1) / 2) * alto + 68;
    for (const w of r) { const an = c.measureText(w[0]).width; c.save(); c.translate(X / 2, Y / 2); c.scale(esc, esc); pon(c, w, x, y, an, i++); c.restore(); x += an + espacio; } });
}

const GLSL = `#version 300 es
precision highp float; out vec4 O; uniform vec2 R; uniform float T;
float h11(float n){return fract(sin(n*91.345)*47453.5453);} float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h22(vec2 p){float n=h21(p);return vec2(n,h21(p+n+17.));}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
`;
// WebGL fuera de pantalla. programas = { nombre: GLSL + "..." }; pasa(nombre, destino o null, uniformes, texturas).
function motor(programas) {
  const c = document.createElement("canvas"); c.width = W; c.height = H;
  const gl = c.getContext("webgl2", { antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  if (!gl) throw new Error("Este estilo necesita WebGL2"); gl.getExtension("EXT_color_buffer_float"); gl.getExtension("OES_texture_float_linear"); gl.bindVertexArray(gl.createVertexArray());
  const compila = (tipo, src, n) => { const s = gl.createShader(tipo); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error("GLSL " + n + ": " + gl.getShaderInfoLog(s)); return s; };
  const prog = {}; for (const k in programas) { const p = gl.createProgram(); gl.attachShader(p, compila(gl.VERTEX_SHADER, "#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}", k)); gl.attachShader(p, compila(gl.FRAGMENT_SHADER, programas[k], k)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(k + gl.getProgramInfoLog(p)); prog[k] = p; }
  const ajusta = (t, mips) => { gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); };
  const destino = (w, h, mips) => { const t = gl.createTexture(); w = Math.round(w); h = Math.round(h); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, mips ? 8 : 1, gl.RGBA16F, w, h); ajusta(t, mips); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h, mips }; };
  const textura = () => { const t = gl.createTexture(); ajusta(t, true); return { t }; };
  const sube = (x, ctx) => { gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, x.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, ctx.canvas); gl.generateMipmap(gl.TEXTURE_2D); };
  const pasa = (n, d, u = {}, tex = {}) => { const p = prog[n], L = k => gl.getUniformLocation(p, k), w = d ? d.w : W, h = d ? d.h : H; gl.useProgram(p); gl.bindFramebuffer(gl.FRAMEBUFFER, d ? d.f : null); gl.viewport(0, 0, w, h); gl.uniform2f(L("R"), w, h);
    for (const k in u) { const v = u[k]; Array.isArray(v) ? Array.isArray(v[0]) ? gl["uniform" + v[0].length + "fv"](L(k), v.flat()) : gl["uniform" + v.length + "f"](L(k), ...v) : gl.uniform1f(L(k), v); }
    let i = 0; for (const k in tex) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[k].t); gl.uniform1i(L(k), i++); } gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (d && d.mips) { gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, d.t); gl.generateMipmap(gl.TEXTURE_2D); } };
  return { pasa, destino, textura, sube, canvas: c };
}
