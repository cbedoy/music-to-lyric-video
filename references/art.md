# Hacer el arte: estilo Bedoy

Para arte propio ve `references/unique-art.md`, y para los otros estilos `references/styles.md`; las reglas y la revisión de aquí valen para todos.

Antes de empezar, lee la skill `hyperframes` y su `references/types/music.md`. De ahí toma el contrato técnico; el proceso y el estilo los manda esta skill: aquí no hacen falta `SPEC.md`, `REVIEW.md`, Studio ni sus propuestas, y sí caben brillos y partículas.

## Reglas

- Un solo mundo visual. Una escena por momento de la canción; cada una muestra lo que la frase significa.
- El coro vuelve al mismo lugar con algo más: más lluvia, el agua más alta, menos luz.
- La letra manda. Define `area` en `captions.style.json` y pon la acción en lo que queda libre. Detrás de la letra, tonos medios u oscuros si la letra es clara. Nada del color de `accent` detrás de ella.
- En los instrumentales la figura principal crece y ocupa el centro.
- Una escena entra antes de la primera palabra que le toca, no a la mitad.
- La esquina inferior derecha es de la firma.

## Técnicas y ejemplos

Tres videos terminados marcan el nivel esperado. Lee completo el más cercano a la idea elegida antes de escribir el tuyo; reutiliza su forma de trabajar, no su historia.

| Técnica | Ejemplo | Sirve para |
|---|---|---|
| Papel recortado, `lyricvideo.paper` | `examples/papel-cielos/` | cuento, ternura, sueños; escenas separadas |
| Neón de noche, `lyricvideo.neon` | `examples/neon-ciudad/` | ciudad, deseo, energía; escenas al golpe de la batería |
| Lienzo continuo, `lyricvideo.lienzo` | `examples/lienzo-al-pasar/` | una sola toma que se transforma; figuras que caminan y bailan; línea que vibra con el audio |

## Dónde va

`video/arte/build.py` genera las escenas y `lv art PROYECTO` lo corre. `publish()` las monta bajo la letra y no toca lo demás. Cambia `build.py`, nunca el HTML generado.

## Papel recortado

`lyricvideo.paper` trae piezas listas: `cloud`, `bank`, `wave`, `feather`, `drop`, `star`, `moon`, `wing`, `girl`, `rain`, `stars`, `letters` y `cut` para cualquier silueta. Para otra técnica, usa `Scene` y dibuja tu propio SVG.

```python
from pathlib import Path
from lyricvideo.paper import *

noche = Scene("noche", 16.0, 36.0, NIGHT, "bottom")      # nombre, inicio y fin en la canción, fondo, por dónde entra
stars(noche, 18)
barco, dibujo = noche.group(cut("M-200 0H200L120 90H-120Z", CREAM), 960, 800)
noche.add(dibujo)
noche.sway(barco, {"rotation": -6}, {"rotation": 6}, 2.0)              # vaivén de 2 s
noche.to(barco, {"x": 600}, noche.t(30.5), 3, "power2.inOut")          # t() convierte el segundo de la canción
publish(Path(__file__).resolve().parents[1], [noche])
```

- `group` devuelve el id animable y el dibujo ya colocado: mueve el id, nunca agregues `transform` a mano a lo que se anima.
- `anim` da el estado inicial y final; `to` sigue desde donde quedó. Dos movimientos del mismo elemento no deben encimarse.
- Las escenas vecinas se enciman unos 0.6 s para que la hoja nueva tape a la anterior.
- Para vertical, llama `canvas(1080, 1920)` antes de crear escenas y recompón: no es un recorte del horizontal. Deja libre el quinto de abajo y la orilla derecha, que tapan los botones de Shorts, Reels y TikTok; la letra ya se queda entre 8 y 78 % de la altura.

## Neón

`lyricvideo.neon` trae `skyline`, `tower`, `sign`, `window`, `traffic`, `walker`, `kneeling`, `seated`, `candle`, `sky` y `glow`. `pulse(escena, id, golpes, bajo, alto, dur)` hace latir algo en los segundos que da `rhythm.hits(canción, inicio, fin, separación)`.

## Lienzo continuo

`build.py` solo monta la película; el dibujo va en `mundo.js`, con `escena(t)` (dónde está todo en el segundo `t`) y `dibuja(t)` (lo pinta). `lv tempo PROYECTO` da el tiempo y el primer golpe para `beat(t)`.

```python
from pathlib import Path
from lyricvideo.lienzo import World, publish
aqui = Path(__file__).resolve().parent
publish(aqui.parent, [World("mundo", 0, 226.77, aqui / "mundo.js", titles=[{"text": "TÍTULO", "top": 215, "size": 190, "in": .7, "out": 3.9}])])
```

`lienzo.js` ya está cargado antes de tu `mundo.js`:

- **Tiempo:** `key(t, [[segundo, valor], ...])`, `ramp(t, a, b)`, `hump(t, a, b, c, d)` (sube, se queda, baja). Nada de `Math.random` ni estado entre cuadros: usa `rnd(n)` y `noise(x)`.
- **Sonido:** `escucha(t, voz)` al empezar `dibuja`, luego `cuerda(x, t, semilla)` da la línea que vibra; `nivel(MIX, t)` y `nivel(VOZ, t)` dan la fuerza.
- **Cuerpos:** `parado(t, d, s)`, `sentado(t, d, s)`, `camina(b, d, s)` y `abrazoSolo(b)` dan una pose; `baile(b)` da dos, `[A, C]`, en un ciclo de 32 tiempos (abrazo, vuelta, brazos abiertos, giro, caída); `pareja(t, h, h2, sentados, d, s)` da `[a, b, separación]` tomados de la mano aunque midan distinto. `d` es 1 o -1 (mira a derecha o izquierda), `s` desfasa, `b` son tiempos: `beat(t)`.
- **Pose:** `{ hip: [x, y], lean, nod, d, hands: [[x, y], [x, y]], feet: [...] }`, en estaturas, con los pies en `y = 0` y la cabeza en -1. `junta(a, b, f)` mezcla dos, `mueve(p, x, y)` la corre. Píntala con `ctx.setTransform(alto, 0, 0, alto, x, piso); cuerpo(ctx, pose, otra)`; `otra` cambia el peinado y la ropa.
- **Luz:** `lineasDeLuz(e)` y luego `deLuz(e, pinta, alfa)` convierten una silueta en líneas brillantes; `estela` deja el rastro.
- **Color:** `paleta(HORA, h)` mezcla paletas vecinas, así que ir de la 4 a la 6 cruza la 5; `css`, `mix`, `hex`. `flor`, `traza`, `grano` completan.

`lv art` avisa de cada «Brinco»: un valor de `escena(t)` que cambia de golpe más del 8 % de su recorrido. Si es a propósito, porque ocurre tapado, ponle un nombre que empiece con `_`.

Quien camina avanza `estatura * .38` por paso y un paso dura un tiempo: mueve el suelo a esa velocidad o los pies patinan. Una figura parada no cambia de `x`.

## Revisar

Con `lv look PROYECTO --at 3,12.5,40` mira al menos dos cuadros por escena, más los cambios de escena y cada instrumental. Busca: letra que no se lee, figura tapada por la letra, orillas de una pieza asomadas y elementos fuera de cuadro. `lv hf check --json` debe dar `ok: true`. Después de exportar, `lv look PROYECTO --final` hace lo mismo con el MP4 y muestra sus datos.

La primera versión nunca es la buena. Errores que ya salieron:

- Sol, luna o halo claro detrás de la letra: bájalo, enrojécelo o muévelo.
- Figuras de luz delante de algo claro: se pierden. Oscurece el fondo.
- Rodillas siempre dobladas, faldas que nadie pidió, pies que patinan.
- La firma grande de los últimos 7 s ocupa la parte baja al centro: sube la escena final.
- Ruido o grano que cambia en cada cuadro: el MP4 pasó de 1 GB. `look --final` dice el peso; de 40 a 110 MB por minuto es normal.
- La firma pequeña también tapa: nada importante abajo a la derecha.
- Una imagen que se puede leer mal. Mira cada cuadro como alguien que no conoce la idea; en una canción de duelo, una figura colgando de un hilo no se deja aunque se vea bonita.

## Imágenes con IA

Solo si las piden y aceptan el costo. Guárdalas en `video/assets/` y usa la misma referencia de estilo en todas.
