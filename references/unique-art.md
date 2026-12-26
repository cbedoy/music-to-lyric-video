# Arte propio

El default. Cada canción recibe un aspecto que no existía: de qué está hecho, cómo se acomoda, cómo se comporta la letra, qué luz tiene y cómo se mueve. No es una paleta nueva sobre un estilo conocido.

## De la canción al material

Parte de `interpretation.md`, no de una lista de estilos bonitos. Contesta en orden:

1. **¿Qué le pasa a quien habla?** En un verbo: espera, se deshace, da vueltas, lo venden, lo jalan.
2. **¿Qué cosa del mundo hace eso mismo?** Un tejido se deshace; un tablero de salidas hace esperar; un imán jala. Ese objeto es el material.
3. **¿De qué están hechas ahí las letras?** De lo mismo que el dibujo: puntadas, paletas, púas, edificios. Es lo que más separa un video de otro.
4. **¿Qué puede cambiar en ese material durante tres minutos?** Si solo da para una imagen, busca otro.

| Descarta la idea si | Porque |
|---|---|
| serviría igual para otra canción | no salió de esta |
| es «un estilo» (retro, neón, minimalista) y no una cosa | termina en decoración |
| la letra es un bloque grande y centrado con un dibujo detrás | es lo que hacía iguales a los videos |
| es lo primero que da el título | es lo literal que la ficha pide evitar |

## Las tres propuestas

Tres materiales distintos, y con composición, letra, luz y cámara distintas entre sí.

1. `lv sketch PROYECTO` muestra los aspectos ya usados. Léelos antes de pensar.
2. `lv sketch PROYECTO tablero` crea `bocetos/tablero/` con `arte.json` y `mundo.js`.
3. Llena `arte.json` y dibuja en `mundo.js`. Basta con que el momento más fuerte quede bien y que lo demás no falle.
4. `lv sketch PROYECTO tablero --at 53.4` saca la imagen en `bocetos/tablero.jpg`. Con dos propuestas o más, `bocetos/comparacion.jpg` las junta. Usa el mismo número de segundos en todas.
5. Mira cada imagen y corrígela antes de enseñarla: la primera nunca es la buena.
6. Enseña la hoja, con la idea de cada una en dos o tres frases y tu recomendación. **No se anima nada que la persona no haya visto.**
7. `lv style PROYECTO propio --sketch tablero` elige una. `lv video` arranca con ese mismo código.

`arte.json`, en palabras concretas:

| Clave | Ejemplo |
|---|---|
| `idea` | quien se queda mira un tablero que anuncia la salida de la otra persona |
| `material` | tablero de estación con paletas mecánicas |
| `composicion` | retícula que ocupa todo; renglones a la izquierda |
| `letra` | cada carácter gira hasta caer en su paleta |
| `paleta` | `["#17181a", "#f4c531", "#d8372c"]`, del más usado al menos usado |
| `luz` · `camara` · `movimiento` | pareja de vestíbulo · inmóvil, de frente · oleadas que giran |
| `fuentes` | `[["Oswald", 700]]`; una que no trae HyperFrames lleva su archivo junto a `mundo.js`: `["Mia", 400, "mia.woff2"]` |

`sketch` rechaza una ficha que repite el material, o tres rasgos, de otra canción, de otra propuesta o del estudio. Compara palabras: no reconoce sinónimos, así que juzga tú también con la lista. Si rechaza, cambia la idea; cambiar solo las palabras de la ficha deja dos videos iguales. `--repeat` es para cuando la persona pide el parecido.

## Escribir `mundo.js`

Define `dibuja(t)`, que pinta en `g` el segundo `t` de la canción. Todo depende de `t`: ni `Math.random` ni estado guardado entre cuadros. Para un cambio con inercia, calcula también el estado anterior, como hace el tablero.

- **Letra:** `frase(t)` da `{ a, z, s, w }`, y cada palabra es `[texto, inicio, fin, clave]`. Ninguna aparece completa después de su inicio. `CLAVES = ["humo"]` elige las destacadas.
- **Formato:** usa `W`, `H` y `ALTO`, nunca medidas fijas: el mismo archivo hace el vertical. Ahí deja libres el quinto de abajo y la orilla derecha.
- **Sonido, tiempo y color:** las piezas de `lienzo.js`, en `references/art.md`. **WebGL y acomodo de renglones:** `motor.js`.
- **Actuación:** define `escena(t)` con la posición de las figuras si quieres que `lv art` avise de los brincos.
- Los nombres de `lienzo.js` y `motor.js` ya existen (`W`, `H`, `g`, `mask`, `toma`, `CREMA`...). Si uno choca, ponle un guion bajo al tuyo.

Lee completo un ejemplo para ver el nivel y la forma de trabajar, no para copiar su idea: `examples/tablero-chicago/` (lienzo 2D, letra en paletas) o `examples/radiografia-chicago/` (luz sumada). `examples/arte-propio/` tiene cinco páginas sueltas de imágenes fijas, tres con sombreadores 3D; no usan este motor.

## Del boceto al video

Después de `lv video`, el código vive en `video/arte/mundo.js`; el boceto queda como registro. Hazlo crecer:

1. Una situación por sección, todas del mismo material. El coro regresa a su lugar con algo más.
2. Ninguna toma pasa de 15 s sin que algo cambie, y los instrumentales se sostienen sin letra.
3. El giro de la ficha tiene que verse en el material: el tablero cambia de «demorado» a «salió».

Revisa con `references/art.md`, sección «Revisar». Si durante el trabajo cambian la paleta o la letra, actualiza `video/arte/arte.json`: es lo que leerán las canciones siguientes.

## Cuándo usar un estilo existente

Solo si pasa una de dos:

- la persona lo pide;
- la idea más fuerte de esta canción **es** el material de ese estilo (`references/styles.md`) y ninguna canción de la carpeta lo usó. Entonces preséntalo como una de las tres propuestas y di por qué.
