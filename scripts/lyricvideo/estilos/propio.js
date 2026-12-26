// Arte propio: el dibujo de esta canción. BORRADOR: cámbialo completo y borra esta línea. Ver references/unique-art.md
// Ya existen, no los vuelvas a declarar: W, H, g (lienzo 2D del cuadro), LETRA, ALTO (true en vertical) y las piezas de motor.js y lienzo.js:
//   frase(t), limpia(palabra), acomoda, compone · lienzo(w, h) · motor({...}) para WebGL · rnd(n), noise(x), clamp, lerp, ramp, hump, key
//   escucha(t, voz), nivel(MIX, t), nivel(VOZ, t), banda(MIX, t, k) · hex, mix, css
// Todo es función de t, el segundo de la canción: nada de Math.random, Date ni estado guardado entre cuadros.
function dibuja(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#888"; g.fillRect(0, 0, W, H);
  const f = frase(t); if (!f) return;
  g.fillStyle = "#000"; g.font = "700 90px 'Oswald'"; g.textAlign = "center";
  g.fillText(f.w.filter(w => t >= w[1] - .03).map(w => w[0]).join(" "), W / 2, H / 2);     // cada palabra: [texto, inicio, fin, clave]
}
