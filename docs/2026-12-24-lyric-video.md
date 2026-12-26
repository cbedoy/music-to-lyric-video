# lyric-video Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Una skill que convierte una canción (MP3, WAV o link de YouTube) en un lyric video tipo karaoke, con arte nacido de la interpretación de la canción.

**Architecture:** Un CLI en Python prepara la canción y produce `lyrics.json`, con el tiempo de cada palabra. Otro comando convierte ese archivo en la capa de letra de un proyecto HyperFrames. `SKILL.md` guía a Claude en las paradas, la interpretación y las escenas, que se escriben para cada canción.

**Tech Stack:** Python 3.12 con `uv`, Demucs, stable-ts (Whisper), pytest, HyperFrames 0.10.69, Node 22, ffmpeg.

**Spec:** `docs/superpowers/specs/2026-12-24-lyric-video-design.md`

## Global Constraints

- Todo vive en `/Users/iambedoy/ai/my-skills/lyric-video/`. Las rutas de este plan son relativas a esa carpeta, salvo `docs/` y `README.MD`.
- Canciones en `~/ai/music-to-video/<slug>/` por defecto; `--out DIR` cambia la carpeta base. Nada de audio, letras, videos ni modelos en el repositorio.
- El entorno de Python va en `~/.cache/lyric-video/venv` (`UV_PROJECT_ENVIRONMENT`). No se toca el Python ni el Node predeterminados.
- HyperFrames corre con `/opt/homebrew/opt/node@22/bin` al inicio del `PATH`, siempre como `npx hyperframes@0.10.69`.
- `setup` muestra el tamaño de las descargas y no descarga nada sin `--yes`.
- Tiempos en segundos (float). `lyrics.json` es la única fuente de tiempos del video.
- Video: 1920×1080 a 30 fps; vertical 1080×1920.
- Nunca se gastan créditos sin un sí explícito, ni en modo sin paradas.
- Mensajes para el usuario en español. Los errores dicen qué hacer, sin traceback.
- Commit por tarea en `master`, como el resto del repositorio, con la línea `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. Sin push.
- Pruebas: `scripts/lyric-video test` (equivale a `uv run pytest`). No usan red ni modelos.

## Review Focus

1. La letra dada no coincide con la grabación (coro extra, versión en vivo): se señalan las líneas, no se inventan tiempos creíbles. → Tarea 4
2. Volver a correr tras corregir la letra: conserva las correcciones y no separa la voz otra vez. → Tarea 3
3. Nombres con acentos, espacios, comillas o `[ID]` de YouTube. → Tarea 1
4. Archivo dañado, sin audio o vacío: error claro y ninguna carpeta a medias. → Tarea 1
5. Letra con `&`, `<`, comillas, `¿¡`: se ve igual en el video y no rompe el HTML. → Tarea 6

## Archivos

    lyric-video/
    ├── SKILL.md
    ├── pyproject.toml, uv.lock
    ├── scripts/lyric-video        # bash: entorno y subcomandos
    ├── scripts/lyricvideo/
    │   ├── cli.py                 # argparse, errores en español
    │   ├── project.py             # carpeta, project.json, caché de pasos
    │   ├── ingest.py              # MP3/WAV/YouTube
    │   ├── text.py                # lyrics.txt <-> líneas
    │   ├── engine.py              # Demucs y stable-ts (único que importa torch)
    │   ├── timing.py              # tiempos -> lyrics.json
    │   ├── check.py               # dudas y medición
    │   ├── review.py              # review.html
    │   └── captions.py            # lyrics.json -> capa de letra
    ├── references/                # lyrics-format.md, interpretation.md, art.md
    └── tests/

Carpeta de una canción: `project.json`, `audio/song.<ext>`, `audio/vocals.wav`, `lyrics.txt`, `lyrics.json`, `report.json`, `review.html`, `video/`, `video-vertical/`.

---

### Task 1: Entorno, proyecto e `ingest`

**Files:**
- Create: `pyproject.toml`, `scripts/lyric-video`, `scripts/lyricvideo/{__init__,cli,project,ingest}.py`
- Test: `tests/test_ingest.py`, `tests/conftest.py`

**Interfaces:**
- Produces:
  - `class UserError(Exception)` en `project.py`; el CLI imprime su mensaje y sale con 2.
  - `slugify(name: str) -> str`
  - `class Project`: `root: Path`, `data: dict`; `Project.load(root)`, `save()`, `song: Path`, `vocals: Path`, `lyrics_txt: Path`, `lyrics_json: Path`
  - `Project.is_fresh(step: str, key: str) -> bool`, `Project.mark(step: str, key: str) -> None` (guardado en `project.json` → `steps`)
  - `file_hash(path: Path) -> str`
  - `ingest(source: str, base: Path, run=subprocess.run) -> Project`
  - `project.json`: `{"slug","title","source","duration","audio_hash","steps"}`
  - CLI: `lyric-video setup [--yes]`, `lyric-video ingest SOURCE [--out DIR]` (imprime la ruta del proyecto), `lyric-video test`, `lyric-video hf ARGS...` (HyperFrames con Node 22)

- [ ] **Step 1: Escribir las pruebas.** `conftest.py` crea un WAV de 2 s con `ffmpeg -f lavfi -i sine` (fixture `tone(name) -> Path`).

```python
def test_slugify():
    assert slugify("Canción \"Rota\" (En Vivo) [dQw4w9WgXcQ]") == "cancion-rota-en-vivo"
    assert slugify("¿¿??") == "cancion"

def test_ingest_wav_with_awkward_name(tone, tmp_path):
    p = ingest(str(tone("Mi Canción 'Ñ' [abc].wav")), tmp_path)
    assert p.song.exists() and p.song.name == "song.wav"
    assert abs(p.data["duration"] - 2.0) < 0.05

def test_same_song_reuses_folder_other_song_gets_suffix(tone, tmp_path): ...
    # misma canción dos veces -> mismo root; otro audio con igual nombre -> termina en "-2"

def test_bad_file_leaves_nothing(tmp_path):
    bad = tmp_path / "x.mp3"; bad.write_text("no soy audio")
    out = tmp_path / "out"
    with pytest.raises(UserError, match="audio"):
        ingest(str(bad), out)
    assert not out.exists() or not list(out.iterdir())

def test_missing_file_and_unsupported_extension(tmp_path): ...  # ambos UserError

def test_youtube_calls_yt_down(tmp_path, tone):
    # run falso: comprueba argv == [<yt-down>, "-o", <dir temporal>, url]
    # y deja ahí "Titulo [ID].mp3"; el proyecto queda en tmp_path/"titulo"

def test_youtube_failure_asks_for_file(tmp_path): ...  # returncode 1 -> UserError que contiene "MP3"
```

- [ ] **Step 2: Escribir `pyproject.toml` y el wrapper.** `requires-python = ">=3.12,<3.13"`; dependencias `demucs`, `stable-ts`, `soundfile`, `numpy`; grupo dev `pytest`; `pythonpath = ["scripts"]`. El wrapper resuelve su ruta real aunque se llame por symlink, exporta `UV_PROJECT_ENVIRONMENT` y ejecuta `uv run --project`. `setup` sin `--yes` no debe invocar `uv run`: lista faltantes (`uv`, `ffmpeg`, `yt-dlp`, Node 22, librerías, modelos), tamaños y espacio libre.
- [ ] **Step 3: Pedir permiso para descargar.** Mostrar la salida de `setup` al usuario; con su sí, correr `setup --yes`.
- [ ] **Step 4: Correr las pruebas.** `scripts/lyric-video test` → FAIL por módulos inexistentes.
- [ ] **Step 5: Implementar.** Validar con `ffprobe` (hay stream de audio y duración > 0) antes de crear la carpeta. `yt-down` se busca en el `PATH` y luego en `../yt-down/scripts/yt-down`.
- [ ] **Step 6: Correr las pruebas** → PASS.
- [ ] **Step 7: Commit** `add lyric-video skill: setup and song ingest`

### Task 2: Letra en texto y `lyrics.json`

**Files:**
- Create: `scripts/lyricvideo/text.py`, `scripts/lyricvideo/timing.py`, `references/lyrics-format.md`
- Test: `tests/test_text.py`, `tests/test_timing.py`

**Interfaces:**
- Produces:
  - `@dataclass Line(text: str, section: str | None)`; `Line.words -> list[tuple[str, bool]]` (palabra, es voz de fondo)
  - `parse_lyrics(raw: str) -> list[Line]`, `format_lyrics(doc: dict) -> str`
  - `@dataclass Timed(text: str, start: float, end: float, confidence: float)`
  - `assign(lines: list[Line], timed: list[Timed], language: str, duration: float, source: str) -> dict`

Formato de `lyrics.txt`: un verso por renglón, sección entre corchetes, voces de fondo entre paréntesis.

Formato de `lyrics.json`:

```json
{"version": 1, "language": "es", "duration": 201.4, "source": "provided",
 "sections": [{"id": "s01", "label": "Coro", "start": 12.1, "end": 30.0}],
 "lines": [{"id": "l001", "section": "s01", "text": "y la lluvia cayó", "start": 12.1, "end": 14.8,
   "words": [{"id": "l001w01", "text": "y", "start": 12.1, "end": 12.3, "confidence": 0.93, "backing": false}]}]}
```

- [ ] **Step 1: Escribir las pruebas.**

```python
def test_repeats_expand():
    assert [l.text for l in parse_lyrics("[Coro x2]\nA\nB")] == ["A","B","A","B"]
    assert [l.text for l in parse_lyrics("[Coro]\nA\n[Verso]\nB\n[Coro]")] == ["A","B","A"]
    assert [l.text for l in parse_lyrics("Hola (x2)")] == ["Hola","Hola"]

def test_backing_words():
    assert parse_lyrics("ven (ven, ven) ya")[0].words == [("ven",False),("ven,",True),("ven",True),("ya",False)]

def test_blank_lines_and_crlf_ignored(): ...
def test_empty_lyrics_is_user_error(): ...

def test_assign_matches_by_position_when_tokens_differ():
    # Whisper parte distinto: "cora","zón" y "te-quiero"
    doc = assign([Line("corazón te quiero", None)],
        [Timed("cora",1,1.5,.9), Timed("zón",1.5,2,.7), Timed("te",2,2.2,.9), Timed("quiero",2.2,3,.9)], "es", 5, "provided")
    w = doc["lines"][0]["words"]
    assert [(x["text"],x["start"],x["end"]) for x in w] == [("corazón",1,2),("te",2,2.2),("quiero",2.2,3)]
    assert w[0]["confidence"] == .7          # la menor de sus partes

def test_repeated_words_keep_order(): ...    # "no no no" -> tres tiempos crecientes
def test_leftover_text_gets_zero_confidence(): ...  # palabra sin tiempo -> confidence 0, start == end del anterior
def test_sections_span_their_lines(): ...
def test_without_labels_gap_over_4s_splits_sections(): ...  # "Parte 1", "Parte 2"
def test_format_then_parse_round_trips(): ...
```

- [ ] **Step 2: Correr** `scripts/lyric-video test tests/test_text.py tests/test_timing.py` → FAIL.
- [ ] **Step 3: Implementar.** `assign` recorre ambos textos por caracteres normalizados (minúsculas, sin acentos ni puntuación), no por comparación de palabras.
- [ ] **Step 4: Correr** → PASS. Documentar ambos formatos en `references/lyrics-format.md`.
- [ ] **Step 5: Commit** `update lyric-video: lyrics text and timing format`

### Task 3: Motor de audio y comando `lyrics`

**Files:**
- Create: `scripts/lyricvideo/engine.py`
- Modify: `scripts/lyricvideo/cli.py`
- Test: `tests/test_lyrics_command.py`

**Interfaces:**
- Consumes: `Project`, `parse_lyrics`, `format_lyrics`, `assign`, `Timed`
- Produces:
  - `class Engine`: `separate(song: Path, out: Path) -> None`; `transcribe(vocals: Path, language: str | None) -> tuple[str, list[Line], list[Timed]]`; `align(vocals: Path, lines: list[Line], language: str | None) -> tuple[str, list[Timed]]`
  - `run_lyrics(project: Project, engine, lyrics_file: Path | None, language: str | None) -> dict`
  - CLI: `lyric-video lyrics PROYECTO [--lyrics FILE] [--language es] [--model large-v3-turbo]`

Reglas: con `--lyrics`, el archivo se copia a `lyrics.txt` y se alinea. Sin él, si ya existe `lyrics.txt` se alinea ese texto. Solo si no hay ninguno se transcribe y se escribe `lyrics.txt`. `source` conserva `"detected"` cuando la letra nació de una transcripción, aunque se haya corregido.

- [ ] **Step 1: Escribir las pruebas con un `FakeEngine` que cuenta llamadas.**

```python
def test_detected_lyrics_write_both_files(): ...
    # separate == 1, transcribe == 1, existen lyrics.txt y lyrics.json, source == "detected"

def test_edit_realigns_without_separating_again(project, fake):
    run_lyrics(project, fake, None, None)
    project.lyrics_txt.write_text("letra corregida")
    doc = run_lyrics(project, fake, None, None)
    assert (fake.separated, fake.transcribed, fake.aligned) == (1, 1, 1)
    assert doc["lines"][0]["text"] == "letra corregida"
    assert project.lyrics_txt.read_text() == "letra corregida"

def test_unchanged_run_does_nothing(): ...       # segunda corrida: ningún contador sube
def test_changing_model_or_language_reruns_alignment(): ...
def test_failed_separation_leaves_no_vocals_file(): ...   # escribe a temporal y renombra
def test_no_words_found_is_user_error_about_instrumental(): ...
```

- [ ] **Step 2: Correr** → FAIL.
- [ ] **Step 3: Implementar.** Demucs `htdemucs` con `--two-stems vocals`, dispositivo `mps`, y `cpu` si falla. stable-ts en `cpu`: `transcribe(...)` y `align(..., original_split=True)`; `confidence` es `word.probability`. Las líneas detectadas salen de los segmentos, partidos si pasan de 8 palabras en la pausa más larga. Tras transcribir se descartan las palabras cuyo intervalo esté bajo −45 dBFS en `vocals.wav`.
- [ ] **Step 4: Correr** → PASS.
- [ ] **Step 5: Probar los modelos de verdad** con una voz de `say` mezclada con un tono: `lyrics.json` contiene las palabras dichas, en orden.
- [ ] **Step 6: Commit** `update lyric-video: vocal separation and word alignment`

### Task 4: `check`: líneas dudosas y medición

**Files:**
- Create: `scripts/lyricvideo/check.py`, `scripts/lyricvideo/review.py`
- Modify: `scripts/lyricvideo/cli.py`
- Test: `tests/test_check.py`, `tests/test_review.py`

**Interfaces:**
- Consumes: `lyrics.json`, `vocals.wav`
- Produces:
  - `find_issues(doc: dict, vocal_db: Callable[[float, float], float]) -> list[dict]`, cada una `{"line","word"|None,"code","message"}`
  - Códigos: `low_confidence` (< 0.4), `too_short` (< 0.04 s), `too_long` (> 6 s), `out_of_order`, `silent` (voz < −45 dBFS), `unmatched_line` (la mitad o más de sus palabras tienen problema)
  - `sample_words(doc: dict, n: int = 30) -> list[str]`: ids repartidos por la canción, determinista, sin voces de fondo
  - `measure(doc: dict, marks: dict[str, float]) -> dict`: `{"within_150ms", "median_ms", "worst": [...]}`
  - `write_review(project: Project, doc: dict, issues: list[dict]) -> Path`
  - CLI: `lyric-video check PROYECTO` (escribe `report.json` y `review.html`), `lyric-video measure PROYECTO marks.csv`

- [ ] **Step 1: Escribir las pruebas.**

```python
def test_clean_song_has_no_issues(): ...
@pytest.mark.parametrize("code", ["low_confidence","too_short","too_long","out_of_order","silent"])
def test_each_problem_is_reported(code): ...

def test_extra_chorus_not_sung_is_flagged_as_unmatched():
    issues = find_issues(doc, vocal_db)   # 4 líneas buenas y 2 con duración 0 y confianza 0
    assert {i["line"] for i in issues if i["code"] == "unmatched_line"} == {"l005","l006"}

def test_sample_is_spread_and_stable(): ...   # 30 ids, cubre los 3 tercios, dos llamadas iguales
def test_measure():
    r = measure(doc, {"l001w01": 1.10, "l001w02": 2.30})   # inicios en 1.0 y 2.0
    assert r["within_150ms"] == 0.5 and round(r["median_ms"]) == 200

def test_review_escapes_lyrics(): ...   # '</script>' y '&' en la letra no rompen la página
```

- [ ] **Step 2: Correr** → FAIL.
- [ ] **Step 3: Implementar.** `review.html` es una sola página sin red, que lee el audio por ruta relativa. Tiene (a) la canción con la letra iluminándose y las líneas dudosas marcadas, cada una con botón para oírla; y (b) las 30 palabras de muestra, cada una con 2 s de onda de `vocals.wav` y reproducción, donde un clic marca el inicio real. La marca calculada queda oculta hasta después del clic, para no sesgar. Un botón descarga `marks.csv` (`word_id,seconds`).
- [ ] **Step 4: Correr** → PASS. Abrir `review.html` del ejemplo de la Tarea 3 y comprobar reproducción, clic y descarga.
- [ ] **Step 5: Commit** `update lyric-video: sync check and review page`

### Task 5: Prueba con una canción real (compuerta)

Requiere una canción del usuario. **No se empieza la Tarea 6 sin pasarla.**

**Files:** Modify: `scripts/lyricvideo/engine.py` y umbrales de `check.py`, solo si la prueba lo pide.

- [ ] **Step 1:** `ingest`, `lyrics` sin letra y `check`. Mostrar la letra detectada y las dudas.
- [ ] **Step 2:** El usuario corrige la letra; se alinea otra vez.
- [ ] **Step 3:** El usuario marca las 30 palabras en `review.html` y pasa `marks.csv`.
- [ ] **Step 4:** `lyric-video measure` → `within_150ms >= 0.90` y ninguna línea en el verso equivocado.
- [ ] **Step 5:** Si no pasa, probar en este orden y volver a medir con las mismas marcas: `--model large-v3`; `refine()` de stable-ts; el alineador CTC de torchaudio detrás de `Engine.align`. Si ninguno alcanza la meta, parar y mostrar los números al usuario.
- [ ] **Step 6:** Anotar resultado, modelo y tiempo de proceso en `references/lyrics-format.md`, sin título ni letra de la canción. Commit `update lyric-video: tune alignment on a real song`

### Task 6: Capa de letra para HyperFrames

**Files:**
- Create: `scripts/lyricvideo/captions.py`
- Modify: `scripts/lyricvideo/cli.py`
- Test: `tests/test_captions.py`

**Interfaces:**
- Consumes: `lyrics.json`
- Produces:
  - `line_windows(doc: dict) -> list[dict]`: `{"id","enter","active","exit"}`
  - `build_captions(doc: dict, style: dict, size: tuple[int, int]) -> str`
  - `video/captions.style.json`: `{"font","weight","size","color","sung","shadow","align","y","uppercase","sections":{"s02":{...}}}`; cada sección puede cambiar cualquier valor
  - CLI: `lyric-video video PROYECTO [--vertical]` crea el proyecto HyperFrames, con la canción como `<audio id="song">` y la duración de `lyrics.json`; `lyric-video captions PROYECTO [--vertical]` reescribe solo `compositions/captions.html`

Tiempos: `active` = inicio de la primera palabra; `enter` = `active − 0.3`, sin bajar de 0.1 ni de la salida de la línea anterior; `exit` = la línea siguiente entra o `end + 0.8`, lo que ocurra primero. La línea siguiente se ve tenue si empieza a menos de 4 s.

- [ ] **Step 1: Escribir las pruebas.**

```python
def test_windows_lead_in_and_no_overlap(): ...     # líneas pegadas: exit[i] <= enter[i+1]
def test_instrumental_gap_has_no_text(): ...       # hueco de 10 s: nada visible en medio
def test_word_fill_uses_exact_times(): ...         # tween de l001w01 empieza en su start y dura end-start
def test_very_short_word_fill_has_minimum(): ...   # duración 0.02 -> tween de 0.08, mismo inicio
def test_text_is_escaped():
    html = build_captions(doc_with('¿Tú & <yo> "así"?'), DEFAULT_STYLE, (1920,1080))
    assert "&lt;yo&gt;" in html and "&amp;" in html
def test_section_style_overrides_base(): ...
def test_every_line_is_a_clip_in_html_with_unique_id(): ...
def test_video_command_never_overwrites_scenes(): ...  # si video/ existe, solo cambia captions.html
```

- [ ] **Step 2: Correr** → FAIL.
- [ ] **Step 3: Implementar.** Antes, leer `~/.claude/skills/hyperframes/references/{format,captions}.md`. Las líneas se escriben en el HTML; el llenado es una segunda copia de la palabra recortada de izquierda a derecha. Todo dentro del 80% central, máximo dos renglones por línea. Fuente en `assets/fonts/` o de las incluidas. `init` va con `--non-interactive --skip-transcribe --skip-skills`.
- [ ] **Step 4: Correr** → PASS.
- [ ] **Step 5: Comprobar en un video real.** Con la canción de la Tarea 5: `hf check --json` sin errores; `hf snapshot --at` en el inicio de 5 palabras muestra la palabra correcta encendiéndose; un MP4 sin arte, visto por el usuario, se siente en tiempo.
- [ ] **Step 6: Commit** `update lyric-video: karaoke caption layer`

### Task 7: `SKILL.md`, referencias y publicación en el repositorio

**Files:**
- Create: `SKILL.md`, `references/interpretation.md`, `references/art.md`
- Modify: `README.MD` (tabla Music, detalle, nota de Claude Code)
- Link: `~/.claude/skills/lyric-video`

**Interfaces:** Consumes: todos los comandos anteriores.

- [ ] **Step 1: Escribir `SKILL.md`** con superpowers:writing-skills. Debe fijar:
  - Descripción que se active con "hazme un lyric video", "video con letra", "karaoke", "video para esta canción", en español e inglés, y no con solo descargar audio (eso es `yt-down`).
  - Si falta la canción, pedir MP3, WAV o link; decir que la letra es opcional.
  - Los 8 pasos del diseño, con su comando y las dos paradas. Parada 1: letra por secciones, dudas marcadas y `review.html`. Parada 2: tres propuestas.
  - Modo sin paradas: solo si lo piden; al final, enumerar las líneas dudosas. El permiso de créditos nunca se salta.
  - Instrumental, letra que no coincide, fallo de YouTube y aviso único de derechos, como en el diseño.
- [ ] **Step 2: Escribir `references/interpretation.md`.** Ficha a llenar en `interpretation.md` de la canción: tema en una frase, quién habla y a quién, emoción por sección, imágenes concretas de la letra, metáforas y su sentido, giro, y qué no mostrar. Las tres propuestas deben diferir en mundo, técnica y punto de vista, no solo en color.
- [ ] **Step 3: Escribir `references/art.md`.** Una escena por sección en `compositions/`, imagen por verso o frase, el coro vuelve y crece, zona libre para la letra y contraste comprobado, vertical recompuesto. Remite a `hyperframes/references/types/music.md` y `spec.md`, sin copiarlos. Higgsfield: solo si lo piden; estimar costo, consultar saldo, esperar el sí, guardar en `assets/`, y usar una misma referencia de estilo.
- [ ] **Step 4: Actualizar README y crear el symlink.** Verificar que `~/.claude/skills/lyric-video` no exista antes.
- [ ] **Step 5: Commit** `add lyric-video skill instructions and docs`

### Task 8: Video completo

**Files:** Modify: lo que la prueba muestre que falla.

- [ ] **Step 1:** Seguir `SKILL.md` al pie de la letra con la canción de la Tarea 5, desde la interpretación. El usuario elige una de las tres propuestas.
- [ ] **Step 2:** `hf check --json` sin errores; `hf snapshot --review`; revisar al menos un cuadro por sección contra la lista "Qué sería un fracaso" del diseño.
- [ ] **Step 3:** Vista previa para el usuario; con su aprobación, exportar. `ffprobe`: 1920×1080, 30 fps, con audio, y duración a menos de 0.1 s de la canción.
- [ ] **Step 4:** Repetir hasta la capa de letra con una segunda canción, esta vez dando la letra. `check` termina y `hf check` no da errores.
- [ ] **Step 5:** Crear la versión vertical de una sección y revisar que la letra quede dentro del cuadro.
- [ ] **Step 6:** Corregir la skill con lo aprendido. Commit `update lyric-video: fixes from first full video`
