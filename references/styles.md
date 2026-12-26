# Estilos hechos

Lo normal es que cada canción tenga arte propio: `references/unique-art.md`. Estos cinco sirven cuando la persona los pide o cuando uno es justo lo que la canción necesita.

| Estilo | Cómo se ve | Va con | Escenas que trae |
|---|---|---|---|
| `bedoy` | siluetas planas, figuras de luz, un hilo que une, letra gruesa que gira | historias con personajes | se dibuja por canción: `references/art.md` |
| `cine-3d` | lugares de noche con luz real, sin personajes; la letra es luz, vaho o neón | nocturnas, de ausencia | `cuarto`, `vidrio`, `ciudad`; en carretera: `camino`, `coche`, `asiento`, `banca`, `espejo` |
| `pintura` | óleo de pinceladas gruesas; la letra va pintada | nostálgicas, íntimas, de paisaje | `habitacion`, `lago`, `tormenta` |
| `grabado` | tinta, papel rasgado y dos colores; palabras recortadas; se mueve a saltos | rock, punk, rabia, ironía | 13 láminas, abajo |
| `tipografia` | sin dibujos: las palabras llenan el cuadro | rápidas, mucha letra, frases fuertes | `llora`, `estalla`, `llena`, `filas`, `ciudad`, `atraviesa`, `late` |

Todos se hacen con código en la computadora de la persona: no gastan créditos. Exportar no gasta tokens; diseñar escenas nuevas sí.

## Elegir

`lv style PROYECTO` los muestra y `lv style PROYECTO pintura` elige uno, antes de `lv video`. Para verlos con la canción misma:

`lv sample PROYECTO --start 43 --length 20 --style cine-3d,pintura` exporta cada fragmento en `muestras/<estilo>.mp4` y una hoja `muestras/comparacion.jpg` con un renglón por estilo. Sin `--style` hace los cuatro que no se dibujan a mano, y también el arte propio si ya se eligió. `bedoy` solo tiene muestra si ese video ya se exportó. Elige un tramo que incluya la frase más fuerte. Con `--vertical` salen en 1080×1920, como `muestras/<estilo>-vertical.mp4`. Córrelo como tarea de fondo: tarda alrededor de un minuto por cada 20 s y estilo.

## Hacer el video en un estilo con letra propia

`lv video` deja `video/arte/build.py` y `mundo.js` con tomas de arranque que rotan las escenas del estilo. **Eso es un borrador, no el video.** Tu trabajo es `mundo.js`:

```js
const TOMAS = [                                   // segundos de la canción; el corte cae entre frases
  { a: 0, z: 29, escena: "ciudad" },
  { a: 29, z: 43.2, escena: "muelle", rayos: [31.2, [35, .4]] }];   // rayos: golpes de luz, con fuerza opcional
const CLAVES = ["humo", "frío"];                  // palabras que se destacan; sin esto, la nota más larga de cada frase
const COLORES = { golpe: "#1f8a5b" };             // cambia la paleta del estilo; sus nombres están al inicio de su .js
const ESCENAS = { muelle(t, k, o) { ... } };      // escenas propias: pintura y tipografia
```

1. Cada toma responde a lo que su frase dice. Una escena del estilo que no viene al caso se cambia por una propia.
2. Mínimo dos escenas propias por canción, y paleta propia: es lo que evita que dos videos del mismo estilo parezcan el mismo.
3. Ninguna toma pasa de 15 s sin que algo cambie, y el coro regresa a su lugar con algo más.
4. En los instrumentales no hay letra: ahí la imagen tiene que sostenerse sola.

### Láminas de `grabado`

| Lámina | Sirve para |
|---|---|
| `ojo` · `rayos` | llanto, mirada; dos ojos que lanzan rayos (`rayos: [s]`) |
| `labios` | beso, silencio, separación: se rasgan |
| `pulmones` · `mano` | respirar, llenarse; humo que no se agarra |
| `polilla` | presagio, noche, alguien que llega |
| `rio` | llorar hasta inundar, irse en barco |
| `cabeza` · `vortice` | obsesión, locura; caer adentro, instrumental |
| `rosas` | dos que se mezclan, aroma, celos |
| `luna` · `reloj` | sueño que se derrite; insomnio, espera |
| `ciudad` | distancia, frío, título |

Ajustes de una toma: `color: { papel, tinta, golpe, frio }` cambia la tinta solo ahí (papel oscuro y tinta clara da un negativo nocturno), `fondo` 0 a 4, `sitio`, `cam`, `titulo: [["NOMBRE", entra, sale, true]]` en los instrumentales y `cierra: s` para que el ojo se cierre. Reserva una paleta por sección para que el segundo coro no sea el primero repetido, y en el instrumental corta en los golpes de la banda. Los nombres de `mundo.js` no pueden repetir los del lienzo (`OCRE`, `mix`...). Líquido en rojo o vino parece sangre: `rio` va en azul.

### Carretera de `cine-3d`

| Escena | Qué se ve | Dónde va la letra |
|---|---|---|
| `camino` | la carretera de noche, con postes, matorrales y montañas | letrero de neón al que uno se acerca |
| `coche` | tablero y parabrisas de un coche viejo | luz en el parabrisas |
| `asiento` | la ventana del copiloto, empañada | escrita con el dedo |
| `banca` | el lugar vacío, de frente | proyectada en el respaldo |
| `espejo` | el retrovisor y lo que viene atrás | debajo del espejo |

Opciones de la toma; donde dice `[de, a]` cambia a lo largo de ella: `hora: [de, a]` (0 noche, 1 sale el sol), `vel` en m/s, `lobo: [distancia de, a, lado]` (adelante en `camino`, atrás en `espejo`), `cartas: 1` (arden frente a los faros), `arena: 1` (desierto con huellas), `foto: 1` en `banca`, `paso` (faros que cruzan, 0 a 1.3), `faros`, `rayos`, `titulo`, `luz: [de, a]` para abrir o cerrar en negro, y `letra: [x, y, ancho]`.

- En `camino` con letra usa `vel` de 5 a 7: más rápido, el letrero empieza demasiado lejos para leerse. Deja `vel` de 25 a 48 para instrumentales.
- Haz que `hora` avance entre tomas y nunca regrese, salvo en un sueño.
- `retro: 1` muestra el espejo en `coche`, pero tapa la letra: solo sin frase.

### Escenas propias

Lee antes `scripts/lyricvideo/estilos/motor.js` y el `.js` del estilo.

- **pintura:** `ESCENAS.x = (t, k, o) => ({ caja: [x0, y0, x1, y1], vort: [[x, y, fuerza], ...4] })`. Dibuja un boceto simple en `b` (canvas de 960×540): manchas de color y siluetas con contraste. El motor pone las pinceladas; lo que mida menos de 8 px se pierde. `caja` es la zona de la letra (0 a 1) y `vort` los remolinos, en alturas de cuadro desde abajo a la izquierda.
- **tipografia:** `ESCENAS.x = (t, f, o) => {}` dibuja la frase `f` en `g`. `muro` reparte las palabras, `ajusta` estira una a su caja, `entra(t, palabra)` da su entrada y `pulso(t)` la fuerza de la música.
- **cine-3d y grabado:** sus escenas son sombreadores (GLSL). `camara: k => ({ uRo, uLook, uF })` en una toma cambia el encuadre de `cine-3d`, y `luz` su exposición; `sitio: [x, y, ancho, alto]` mueve los recortes de `grabado`. Para un lugar nuevo copia el `.js` del estilo junto a `mundo.js` y pásalo con `Film(..., kit=aqui / "cine-propio.js")`.

## Vertical

Los cinco estilos salen también en 1080×1920, para Shorts, Reels y TikTok. En los cuatro con letra propia, la misma película sirve para los dos formatos: `lv video PROYECTO --vertical` copia `video/arte/` a `video-vertical/arte/` la primera vez, y desde ahí cada una se edita aparte. Todos los comandos siguientes llevan `--vertical`.

- El encuadre pensado para el horizontal (`cam`, `sitio`, `caja`, `letra`, `camara`) se ignora en vertical y manda el del estilo. Para cambiarlo en una toma, sin afectar el horizontal: `alto: { cam: [0, .4, .5], sitio: [.06, .1, .88, .25] }`. En `alto` cabe cualquier otra opción de la toma.
- La letra va arriba y el dibujo en medio. No pongas nada importante en el quinto de abajo ni en la orilla derecha: ahí van los botones de las aplicaciones. La firma ya queda arriba de ellos.
- Una escena propia de `pintura` se recorta por el centro; `alto: { marco: [acercamiento, x, y] }` elige qué parte del boceto de 960×540 se ve. En `tipografia` usa `W` y `H`, nunca medidas fijas. Una copia propia de un `.js` de estilo hecha antes de este soporte no lo trae.
- Bedoy se dibuja aparte: `canvas(1080, 1920)` y otra composición, `references/art.md`.
- Revisa el video completo con `lv look PROYECTO --vertical`: los dos formatos fallan en lugares distintos.

## Revisar

Lo mismo que en `references/art.md`, y además:

- Lee cada cuadro sin conocer la idea. Una línea vertical sobre la cabeza de alguien parece una soga; gotas rojas o cafés parecen sangre; algo parado entre dos ojos parece nariz. Ya pasaron las tres.
- Que cada palabra se lea a tiempo, también la última antes de un corte.
- Destellos de cuadro completo: nunca más de dos por segundo.

Una escena nueva que sirva para otras canciones se agrega al estilo, con su nombre en `styles.py`, su prueba y su commit.
