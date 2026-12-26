---
name: music-to-lyric-video
description: Use when the user wants a lyric video, karaoke video or video con letra for a song, gives an MP3, WAV or YouTube link to turn into a video, or wants to fix the lyrics, timing, art, signature or export of one, or upload it to YouTube. Triggers include "hazme un lyric video", "video con la letra de esta canción", "karaoke de esta rola", "la letra va desfasada", "hazlo vertical", "súbelo a YouTube". Not for only downloading audio (yt-down).
---

# music-to-lyric-video

Convierte una canción en un video con letra cinética: cada palabra entra cuando se canta, sobre arte que nace de lo que la canción significa. Cada canción recibe un arte propio; hay además cinco estilos hechos, por si uno le queda o la persona lo pide. La letra correcta va antes que el arte: un error de letra arruina el video y obliga a exportar otra vez.

Abajo, `lv` es esta función; defínela en cada comando de terminal, con la carpeta de esta skill: `lv() { bash "${CLAUDE_SKILL_DIR}/scripts/music-to-lyric-video" "$@"; }`. Cada canción vive en `~/ai/music-to-video/<nombre>/`, fuera de este repositorio.

## Qué pedir

Solo la canción: MP3, WAV o link de YouTube. La letra es opcional. Si falta la instalación, `lv setup` dice qué descargaría y cuánto pesa; usa `lv setup --yes` cuando la persona acepte.

## Pasos

| # | Paso | Comando |
|---|---|---|
| 1 | Preparar la canción | `lv ingest 'CANCION'` |
| 2 | Detectar, corregir contra la letra publicada y poner tiempos | `lv lyrics PROYECTO` (`--lyrics F` si dieron letra) |
| 3 | Buscar dudas | `lv check PROYECTO` |
| 4 | **PARADA 1: letra** | `lv approve PROYECTO` cuando la persona la dé por buena |
| 5 | Interpretar | `references/interpretation.md` |
| 6 | **PARADA 2: arte** | tres propuestas con su imagen, `lv sketch` (`references/unique-art.md`); luego `lv style PROYECTO propio --sketch NOMBRE` |
| 7 | Crear el video, con la firma | `lv video PROYECTO` (`--vertical` para 1080×1920, en cualquier estilo: `references/styles.md`) |
| 8 | Hacer el arte | Propio: `references/unique-art.md`. Bedoy: `references/art.md` y su ejemplo en `examples/`. Los demás: `references/styles.md`. Luego `lv art PROYECTO` |
| 9 | Revisar y corregir, las vueltas que hagan falta | `lv look PROYECTO --at 3,12.5,40` y, dentro de `video/`, `lv hf check --json` |
| 10 | Exportar con los datos del autor | `lv export PROYECTO`, como tarea de fondo |
| 11 | Revisar el MP4, abrirlo y entregarlo con su descripción | `lv look PROYECTO --final`; `descripcion.md` y `lv youtube PROYECTO` (no sube nada) |
| 12 | Subir a YouTube, solo si lo pide | `references/youtube.md` |

Un proyecto que ya existe se retoma donde quedó: mira `project.json`, `interpretation.md`, `bocetos/` y `video/arte/`. Si ya tiene video, conserva su estilo.

### Letra (pasos 2 a 4)

- `lyrics` busca la letra en lrclib.net con el artista y el título del archivo. Corrige las palabras mal oídas, y usa el inicio y la duración de cada frase para reubicar las que quedaron fuera de lugar. La detección original queda en `lyrics.detectada.txt`, y toda letra reemplazada en `lyrics.anterior*.txt`.
- **Si dice "Sin letra publicada"**, el título suele estar mal escrito. Busca en la web el nombre exacto y repite: `lv lyrics PROYECTO --detect --artist "..." --track "..."`. Si tampoco existe, `check` hace una segunda escucha y señala dónde difiere.
- Lee toda la letra tú, buscando frases sin sentido y coros que cambian una palabra entre repeticiones. Que `check` no marque algo no prueba que esté bien.
- En la Parada 1 entrega: cuántas líneas hay, qué corrigió la letra publicada (minuto, oído, publicado), qué sigue dudoso con su minuto, y `review.html` abierto. No copies la letra completa en el chat.
- Marca `[Verso 1]`, `[Coro 1]`, `[Puente]`... en `lyrics.txt` antes de aprobar: la letra publicada no trae secciones, y sin ellas `sections` no puede distinguir los coros.
- Las correcciones van en `lyrics.txt`; luego `lv lyrics PROYECTO` ajusta solo lo que cambió. Formato: `references/lyrics-format.md`.
- `video`, `captions` y `export` se niegan sin letra aprobada. Cualquier cambio en la letra pide aprobarla otra vez.
- Si la persona pidió no detenerse, aprueba tú y enumera al final cada línea dudosa con su minuto.

### Paradas

Junta la 1 y la 2 en un solo mensaje cuando la letra tenga pocas dudas, y termina con una sola pregunta. Si la persona responde la idea y no objeta la letra, está aprobada. Si aclara de qué habla la canción, corrige `interpretation.md` antes de dibujar: su lectura manda sobre la tuya.

### Arte

Cada canción diseña su propio arte. La persona elige viendo imágenes, no nombres de estilos: enséñale `bocetos/comparacion.jpg` con la idea de cada propuesta y cuál recomiendas.

- Si pide un estilo hecho («hazlo en pintura»), úsalo: `lv style PROYECTO pintura` y tres ideas en ese estilo, según `references/styles.md`.
- Si pregunta qué estilos hay, `lv style PROYECTO` los lista y `lv sample PROYECTO --start S --length 20` los exporta con su canción.
- Propón tú un estilo hecho solo en el caso que describe el final de `references/unique-art.md`.
- Si pidió no detenerse, haz solo la propuesta que recomendarías, revisa su imagen y sigue. Dilo en la entrega.

### Entrega

Da la ruta del MP4 y de `youtube/descripcion.txt`, qué se ve en dos o tres frases y los minutos dudosos de la letra. Di que no puedes oír el video: la sincronía la confirma la persona.

### Evidencia

Solo para el autor de la skill, en su repositorio `cbedoy/music-to-lyric-video`; en cualquier otra instalación, sáltalo. Cuando la persona apruebe el video, agrega su mejor momento a la galería de la skill con `lv evidence PROYECTO --at S --alt "..."`. Sigue antes «El sitio se documenta solo» en `AGENTS.md`: ahí están las reglas de letra ajena y de publicación.

### Créditos

Todo se hace con código, sin costo. Imágenes con IA (Higgsfield) solo si las piden: muestra antes el costo y el saldo, y espera un sí. Esto vale también en modo sin paradas.

## Letra en pantalla

Esto es para Bedoy. El arte propio y los otros estilos dibujan su propia letra dentro del arte (`mode` queda en `art`) y se ajustan en `mundo.js`.

`video/captions.style.json`; después de editarlo, `lv captions PROYECTO`.

| Clave | Qué cambia |
|---|---|
| `font`, `sung`, `accent`, `under` | fuente, color, color de la palabra clave, sombra |
| `glow` | `[normal, clave]`: tubos de neón; pide `font` Nunito y `cut` 0 |
| `spin` | giro de entrada: ~40 canción suave, ~70 normal, ~120 agresiva |
| `cut` | irregularidad de las letras; 0 las deja rectas |
| `turn` | si el mundo gira 90° o 180° entre frases |
| `area` | zona de la letra en % `[izquierda, arriba, derecha, abajo]`; deja libre el resto para el arte |
| `strong`, `breaks` | ids de palabras clave a mano y de palabras donde cortar frase |
| `sections` | cualquiera de las anteriores por sección (si cambia `area`, la letra empieza toma nueva): `{"s02": {"accent": "#f00"}}` |
| `mode` | `kinetic` (normal) o `karaoke` |

## Firma y datos del autor

La firma de cada persona va en `~/.config/music-to-lyric-video/signature.json`, con el formato de `signature.json` de esta carpeta (que es la del autor de la skill). Como plugin, el comando se niega a firmar con la del autor: pide a la persona sus datos y guárdalos ahí, sin `made_with`. Avísale entonces que sus videos llevan también, pequeño, el crédito «Skill made by Bedoy 🌶️ 🇲🇽», en pantalla, en los datos del MP4 y en la descripción. No lo quites ni lo edites.

La firma guarda el texto (puede llevar un emoji en medio), los emojis del final (o vacío), el autor y sus enlaces. `video` pone la firma pequeña durante todo el video y grande en los últimos 7 s, solo si la letra termina al menos 1.5 s antes de ese tramo. `export` escribe autor, LinkedIn y GitHub en el MP4 y acredita la música a su artista. Usa siempre `lv export`: `lv hf render` no escribe esos datos.

YouTube, Instagram y TikTok borran los metadatos al subir. Recuérdale a la persona poner los enlaces en la descripción.

## Problemas

| Pasa | Haz |
|---|---|
| Falla YouTube | Un reintento; si sigue, pide el archivo |
| Es instrumental | Avisa y ofrece un video sin letra: `lv lyrics PROYECTO --instrumental` |
| Se oye voz sin letra en un tramo | Suele ser un coro o un «oh» que no está publicado: pregunta si va |
| Una frase entra tarde o temprano | Revisa ese minuto en `review.html` y corrígela con `lv move PROYECTO l047 196.02` (el final es opcional; el id sale en `check`; se conserva al volver a alinear); si toda la canción va corrida, la letra publicada es de otra versión: `--detect --offline` |
| `lv art` avisa de un «Brinco» | Una figura salta entre dos cuadros: revisa los tiempos de `escena(t)` en ese segundo |
| El render se cancela solo | Se cerró la terminal que lo lanzó: córrelo como tarea de fondo del harness, sin `nohup` ni `&` |

La primera vez que el video use música ajena, avisa que publicarlo puede traer reclamos de derechos.
