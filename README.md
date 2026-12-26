# music-to-lyric-video

Skill de Claude Code que convierte una canción en un lyric video: cada palabra entra cuando se canta y el arte nace de lo que la canción significa.

## Qué hace

1. Recibe un MP3, un WAV o un link de YouTube. La letra es opcional.
2. Separa la voz, detecta la letra, la compara con la publicada en lrclib.net (solo envía artista y título) y mide el tiempo de cada palabra.
3. Se detiene para que apruebes la letra y elijas el estilo y la idea visual.
4. Dibuja y anima todo con código, sin créditos, en uno de cinco estilos: **Bedoy** (el default, con tres técnicas en `examples/`), **Cine 3D**, **Pintura al óleo**, **Grabado y collage** y **Tipografía pura**. `sample` exporta un fragmento en cada uno para compararlos. Ver `references/styles.md`.
5. Exporta un MP4 de 1920×1080 o 1080×1920 con tu firma y tus datos.
6. Prepara título, descripción, etiquetas, subtítulos y miniatura para YouTube, y lo sube solo si tú lo pides. Ver `references/youtube.md`.

## Instalar

Requiere macOS con Apple Silicon, `uv`, `ffmpeg`, `yt-dlp` y Node 22, y la skill `hyperframes` (`npx hyperframes skills update`).

```bash
git clone git@github.com:cbedoy/music-to-lyric-video.git
ln -s "$PWD/music-to-lyric-video" ~/.claude/skills/music-to-lyric-video
music-to-lyric-video/scripts/music-to-lyric-video setup        # dice qué descargaría, unos 2.5 GB
music-to-lyric-video/scripts/music-to-lyric-video setup --yes
```

Abre una sesión nueva y pide: «hazme un lyric video de esta canción».

## Personalizar

`signature.json` tiene la firma, el autor, los enlaces y la línea sobre la skill que va en la descripción.

## Probar

`scripts/music-to-lyric-video test`

Las canciones, letras y videos viven fuera de este repositorio. La música es de sus autores: publicar un video con ella puede traer reclamos de derechos.
