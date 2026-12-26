# Formatos de la letra

## `lyrics.txt`: lo que se revisa y corrige

    [Verso]
    Primera línea que se canta
    Segunda línea (coro de fondo)

    [Coro x2]
    Esto se canta dos veces

    [Verso 2]
    Una línea que se repite (x3)

    [Coro]

- Un verso por renglón: cada renglón es una línea en pantalla. Lo ideal es de 3 a 8 palabras.
- `[Nombre]` abre una sección. Una sección sin letra repite la que ya tenía ese nombre.
- `x2` o `(x2)` repite una sección o una línea.
- Entre paréntesis van las voces de fondo. Se muestran, pero más discretas.
- Debe decir lo que se canta en esta grabación, incluidas las repeticiones.
- Al corregirla, vuelve a correr `music-to-lyric-video lyrics PROYECTO`: alinea otra vez sin separar la voz de nuevo.

## `lyrics.json`: los tiempos

Lo genera `music-to-lyric-video lyrics` y es la única fuente de tiempos del video. No se edita a mano: para mover una frase usa `music-to-lyric-video move PROYECTO l047 196.02 [fin]`.

```json
{"version": 1, "language": "es", "duration": 201.4, "source": "provided",
 "sections": [{"id": "s01", "label": "Coro", "start": 12.1, "end": 30.0}],
 "lines": [{"id": "l001", "section": "s01", "text": "y la lluvia cayó", "start": 12.1, "end": 14.8,
   "words": [{"id": "l001w01", "text": "y", "start": 12.1, "end": 12.3, "confidence": 0.93, "backing": false}]}]}
```

- Los tiempos están en segundos desde el inicio de la canción.
- `source`: `reference` si el texto salió de la letra publicada (detalle en `reference.json`), `provided` si la letra la dio la persona, `detected` si salió del audio (aunque después se corrigiera).
- `confidence`: de 0 a 1. Un 0 significa que la palabra no se encontró en el audio y su tiempo no es real.

## `reference.json`: la letra publicada

Lo guarda `music-to-lyric-video lyrics` cuando encuentra la canción en lrclib.net: inicio y fin de cada frase, ya ajustados a esta grabación, y `differences` con lo que se había oído distinto. `timed: false` significa que solo sirvió el texto, porque los tiempos eran de otra versión.
