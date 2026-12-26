# Instrucciones del proyecto

Cada cambio a la skill lleva su prueba y su commit inmediato, con un mensaje que diga qué cambió. Antes de subirlo, corre `scripts/music-to-lyric-video test`. Nunca subas canciones, letras, videos ni credenciales. Única excepción: los ejemplos del README, en `site/images/`: fragmentos sin audio de 5 s como máximo. Con letra visible, solo de canciones propias; de otros artistas, solo momentos instrumentales. Los estudios de arte (`site/images/unique-art/`) son imágenes fijas y solo llevan el título de la canción, nunca su letra.

## El sitio se documenta solo

`site/` es la página pública: https://music-to-lyric-video.vercel.app. La galería sale de `site/evidence.json` y se escribe igual en `site/index.html` y en `README.md`: no edites a mano lo que está entre las marcas `evidence`.

- **Al terminar cada video aprobado por la persona**, agrega su mejor momento sin que lo pida: `scripts/music-to-lyric-video evidence PROYECTO --at SEGUNDO --alt "what is seen, in English" --technique "Style, technique"`. Mira antes el tramo con `look`. El comando quita el audio, hace la imagen fija y actualiza las dos páginas.
- **Si el video ya está en YouTube**, agrega `--youtube LINK` (o `"youtube": "ID"` en `evidence.json`) para que se reproduzca desde el sitio. Solo con links que dio la persona; si el video no es público, avísale antes de subirlo.
- **Letra visible solo en canciones de la persona**, con `--own`. Sin eso, el comando rechaza los tramos con letra. No uses `--own` para saltarte ese aviso: si no sabes de quién es la canción, pregunta.
- **Arte propio que valga como ejemplo:** si es de una canción de la persona, copia su `arte.json` y `mundo.js` a `examples/NOMBRE/`, agrégalo a `STUDIES` en `unique.py` para que nadie lo copie, y a `docs/unique-art.md` con su imagen. Nunca pongas en el código la letra de una canción ajena.
- **Estilo nuevo o cambio de proceso:** actualiza también, en inglés, los estilos o los pasos en `site/index.html`, `README.md` y `docs/how-it-works.md`, con una muestra del estilo en `site/images/style-NOMBRE.webp` y `.jpg`.
- Si editas `evidence.json` a mano, corre `scripts/music-to-lyric-video site`.
- Todo va en un commit con las pruebas en verde. Al subir a `main`, Vercel publica el sitio solo. Antes de subir, di qué evidencia nueva quedará pública.

### Dónde se publica

- **Vercel:** proyecto `music-to-lyric-video`, equipo `cbedoys-projects`, carpeta raíz `site`. Es HTML sin compilación. Después de subir, comprueba que la página responda y muestre la evidencia nueva. Si no se publicó sola: `vercel deploy --prod` desde la raíz del repositorio.
- **GitHub Pages:** https://cbedoy.github.io/music-to-lyric-video/, con `.github/workflows/pages.yml`. Se publica solo al cambiar `site/`. La dirección principal es la de Vercel.
- El repositorio y la página son públicos. Nunca subas algo que no deba ver cualquiera, tampoco en el historial. No cambies la visibilidad sin que la persona lo pida.

## Plugin

El repositorio es también su propio marketplace (`.claude-plugin/`): se instala como `music-to-lyric-video@bedoy`.

- **El nombre es permanente.** Sube `version` en `plugin.json` cada vez que un cambio de la skill deba llegar a quien la instaló.
- Antes de subir: `claude plugin validate . --profile directory --strict`.
- Nada de la skill puede depender de `~/.claude/skills/`: usa `${CLAUDE_SKILL_DIR}`.
- **El crédito del autor siempre aparece** en los videos de otras personas: `CREDIT` y `MADE_WITH` en `signature.py`. No agregues una opción para quitarlo, y mantenlo avisado en `README.md` y en el sitio.
- Si cambian los comandos de instalación o de uso, actualiza `README.md` y la sección «Use it» de `site/index.html`.

`.claude/CLAUDE.md` solo importa este archivo: los cambios van aquí.
