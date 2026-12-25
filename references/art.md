# Hacer el arte

Antes de empezar, lee la skill `hyperframes` y sus `references/types/music.md` y `references/spec.md`.

## Reglas

- Un solo mundo visual. Una escena por momento de la canción; cada una muestra lo que la frase significa.
- El coro vuelve al mismo lugar con algo más: más lluvia, el agua más alta, menos luz.
- La letra manda. Define `area` en `captions.style.json` y pon la acción en lo que queda libre. Detrás de la letra, tonos medios u oscuros si la letra es clara. Nada del color de `accent` detrás de ella.
- En los instrumentales la figura principal crece y ocupa el centro.
- Una escena entra antes de la primera palabra que le toca, no a la mitad.
- La esquina inferior derecha es de la firma.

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
- Para vertical, llama `canvas(1080, 1920)` antes de crear escenas y recompón: no es un recorte del horizontal.

## Revisar

Con `lv hf snapshot --at` mira al menos dos cuadros por escena, más los cambios de escena y cada instrumental. Busca: letra que no se lee, figura tapada por la letra, orillas de una pieza asomadas y elementos fuera de cuadro. `lv hf check --json` debe dar `ok: true`. Después de exportar, saca una hoja de cuadros del MP4 y revísala igual.

## Imágenes con IA

Solo si las piden y aceptan el costo. Guárdalas en `video/assets/` y usa la misma referencia de estilo en todas.
