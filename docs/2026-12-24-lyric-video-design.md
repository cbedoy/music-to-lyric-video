# Skill `lyric-video`: diseño

Estado: aprobado el 2026-12-24.
Marcas: **[tú]** lo dijo el usuario; **[propuesta]** lo decidí yo y se puede cambiar.

## Qué es y para qué

**[tú]** Una skill que recibe una canción, detecta su letra (o usa la que se le dé), interpreta la canción y genera un lyric video tipo karaoke. El arte sale de esa interpretación y cada palabra aparece cuando se canta.

Sin confirmar: para qué se usarán los videos y con qué canciones. Por eso el formato y los puntos de revisión de abajo son propuestas.

## Metas

- **[tú]** Entrada: MP3 o WAV. Si falta la canción, la skill la pide.
- **[tú]** Letra opcional: se detecta o la da el usuario.
- **[tú]** Letra en pantalla en el momento exacto en que se canta.
- **[tú]** Arte o animación basados en lo que dice la canción.
- **[propuesta]** También acepta un link de YouTube, usando el `yt-down` que ya existe.
- **[propuesta]** Funciona en español, inglés y canciones que mezclan ambos.

## Fuera de alcance

- Pista de karaoke sin voz: el video lleva la canción original. Como la voz se separa de todos modos, se puede agregar después.
- Publicar en YouTube, TikTok u otro sitio.
- Buscar la letra en internet: sale del audio o del usuario.
- Playlists: una canción por video.

## Qué sería un fracaso

- La letra se adelanta o se atrasa de forma visible.
- Palabras inventadas que llegan al video sin que nadie las revise.
- Un fondo genérico (partículas, ondas de audio, degradados) que serviría para cualquier canción.
- Letra ilegible sobre el arte.
- Gastar créditos sin permiso.

## Enfoques considerados

| | Ventaja | Desventaja |
|---|---|---|
| A. Arte con código (HyperFrames) | Sin costo por video, sincronía precisa, escenas editables | Más gráfico que realista |
| B. Clips con IA (Higgsfield) | Más cinematográfico | Gasta créditos, tarda más, estilo menos consistente |
| **C. Híbrido (elegido por el usuario)** | Video completo sin gastar; la IA es una mejora opcional | Dos caminos de arte que mantener |

## Cómo se usa

    /lyric-video ~/Music/cancion.mp3
    /lyric-video 'https://youtu.be/...' --letra letra.txt

También funciona al pedirlo en lenguaje normal.

1. **Preparar.** Copia o descarga la canción y crea su carpeta.
2. **Letra y tiempos.** Separa la voz, transcribe si no hay letra y alinea cada palabra.
3. **PARADA 1: letra.** Muestra la letra por versos, con las líneas dudosas marcadas. El usuario corrige o aprueba. Si corrige, se alinea otra vez.
4. **Interpretación.** De qué trata, qué siente, quién habla, qué imágenes trae la letra y cómo cambia entre secciones.
5. **PARADA 2: idea visual.** Presenta tres propuestas realmente distintas, en palabras: mundo visual, técnica, paleta, tipografía y qué pasa en verso, coro y final. El usuario elige una.
6. **Imágenes con IA (opcional).** Solo si el usuario las pide. Primero se muestra el costo en créditos y se espera un sí.
7. **Construir y revisar.** Crea las escenas, revisa cuadros de cada sección y abre la vista previa.
8. **Exportar.** MP4 cuando el usuario aprueba la vista previa.

Si el usuario pide que no se detenga, se saltan las paradas, excepto la de gastar créditos. Al final se le dice qué líneas quedaron dudosas.

## La letra en pantalla

**[tú, 2026-12-25]** La letra se anima como en https://youtu.be/UMqRA5zAm1w: tipografía cinética. Sustituye al karaoke con llenado como estilo predeterminado.

- Cada palabra entra girando y creciendo, con desenfoque de movimiento, y aterriza en el momento en que se canta. No se muestra antes.
- Las palabras de una frase se apilan en un bloque macizo de renglones del mismo ancho y distinto tamaño. La nota más larga de la frase es la palabra clave: ocupa más y lleva el color de acento.
- La cámara encuadra lo cantado hasta ese momento: empieza cerca y se abre conforme llegan palabras.
- La frase siguiente se arma en el mismo espacio girado 90° o 180°; la anterior queda tenue, de lado.
- Un silencio largo limpia la pantalla. En los instrumentales no hay letra: el arte toma el cuadro.
- Fuente, colores, giro de entrada y cortes de frase se ajustan por canción y por sección. El estilo karaoke sigue disponible con `"mode": "karaoke"`.

## Arte

- Un solo mundo visual por canción, que evoluciona por secciones. Cada verso o frase tiene su imagen; el coro regresa al mismo lugar con más intensidad cada vez.
- La imagen muestra lo que la línea significa, no solo una palabra literal.
- Los cambios de escena siguen las secciones y la energía de la música.
- Se siguen las guías de HyperFrames para videos musicales, incluida su lista de clichés prohibidos.

## Formato [propuesta]

MP4 con la canción completa, 1920×1080 a 30 fps. Opción vertical 1080×1920, recompuesta y no solo recortada.

## Piezas

La parte mecánica son scripts con resultado repetible. La interpretación y el arte los hace Claude siguiendo la skill.

| Pieza | Hace | Entrega |
|---|---|---|
| `setup` | Revisa e instala lo necesario; no toca el Python ni el Node del sistema | Entorno listo |
| `ingest` | Copia MP3/WAV o llama a `yt-down` | `audio/` y `project.json` |
| `lyrics` | Separa la voz, transcribe o alinea | `lyrics.json` y `lyrics.txt` editable |
| `sync-check` | Detecta tiempos imposibles, palabras de baja confianza y líneas que no coinciden con el audio | Reporte |
| `SKILL.md` | Guía los pasos, las paradas, la interpretación y el arte | Proyecto HyperFrames |

`lyrics.json` es el contrato entre el audio y el video. Tiene idioma, duración, secciones y líneas; cada línea tiene palabras con `text`, `start`, `end` (segundos) y `confidence`. El video solo toma tiempos de ahí, nunca escritos a mano.

Cada canción vive en `~/ai/music-to-video/<nombre>/` por defecto; se puede indicar otra carpeta. Los pasos terminados se guardan: corregir una palabra no obliga a separar la voz otra vez.

Estructura dentro de `my-skills`:

    lyric-video/
    ├── SKILL.md
    ├── references/   # interpretación, arte, formato de lyrics.json
    ├── scripts/      # setup, ingest, lyrics, sync-check
    └── tests/

## Tecnología [propuesta]

- **Voz:** Demucs. **Transcripción y alineación:** Whisper con `stable-ts`, que hace ambas. Corren localmente en la Mac M1 Max, dentro de un entorno aislado con `uv` y Python 3.12.
- **Video:** HyperFrames. Pide Node 22.19 o más nuevo; el Node activo es 20, así que la skill usará por ruta el Node 22.23.5 de Homebrew, ya instalado, sin cambiar el predeterminado.
- **IA opcional:** Higgsfield.
- **Espacio:** los modelos y librerías ocupan varios GB; hay unos 40 GB libres. `setup` avisa antes de descargar.
- **Ubicación [tú]:** la skill vive en el repositorio `my-skills`, en la carpeta `lyric-video/`. **[propuesta]** Se enlaza desde `~/.claude/skills/lyric-video`, igual que `yt-down`, y se agrega al README en la sección Music.
- **Fuera del repositorio [propuesta]:** canciones, letras, videos, modelos y el entorno de Python. El repositorio solo guarda la skill, sus scripts y sus pruebas.

## Riesgo principal y primera prueba

La voz cantada se alinea peor que la voz hablada: notas largas, coros encimados, rap rápido, efectos. Por eso lo primero que se construye es `lyrics`, y se prueba con una canción real antes de tocar el arte.

**Criterio:** en 30 palabras repartidas por la canción y marcadas a mano, al menos 90% empieza a menos de 0.15 s de la voz, y ninguna línea aparece en el verso equivocado. Si no se cumple, se prueba otro alineador detrás del mismo `lyrics.json`.

## Casos difíciles

- **La letra dada no coincide** (versión en vivo, coro extra): se marcan las líneas y se pregunta.
- **Coros abreviados** ("Coro x2"): se expanden y se confirman en la parada 1.
- **Voces de fondo:** se conservan entre paréntesis si se entienden; no compiten con la voz principal.
- **Whisper inventa texto en silencios:** se descarta lo que caiga donde la pista de voz está callada.
- **Canción instrumental:** se avisa y se ofrece un video sin letra.
- **Falla YouTube:** se muestra el error y se pide el archivo.
- **Canciones de otros:** se avisa una vez que publicar el video puede traer reclamos de derechos.

## Pruebas

- Automáticas para `ingest`, el formato de `lyrics.json`, `sync-check` y la reutilización de pasos.
- Una canción real de principio a fin, con la medición de sincronía y revisión visual por sección.
- La skill probada con letra y sin letra.

## Queda a criterio de quien construye

Nombres internos, modelo exacto de Whisper, cómo se detectan las secciones y cómo se organizan las escenas, siempre que se cumpla lo anterior.
