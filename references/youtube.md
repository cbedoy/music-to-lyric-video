# Subir a YouTube

Publicar es decisión de la persona, video por video. Un sí de antes no vale para el siguiente.

1. `lv youtube PROYECTO` prepara `youtube/`: título, descripción con la firma y los enlaces, etiquetas, miniatura y subtítulos. No sube nada. `--cover 47` elige el segundo de la miniatura y `--privacy` la privacidad (`private` si no se dice otra cosa).
2. Enseña título, descripción, privacidad y miniatura. Los cambios van en `youtube/video.json`.
3. Pregunta si lo subes y con qué privacidad. Recuerda que la música ajena puede traer un reclamo de derechos.
4. Con el sí: `lv youtube PROYECTO --upload`. Entrega el enlace. Si avisa que faltaron los subtítulos o la miniatura, el mismo comando completa solo eso; nunca sube el video dos veces.

## La primera vez

Estos pasos los hace la persona, porque son su cuenta y sus permisos. No le pidas el archivo ni su contenido en el chat.

1. En https://console.cloud.google.com crea un proyecto y activa **YouTube Data API v3**.
2. Configura la pantalla de consentimiento como «Externo» y agrega su propio correo como usuario de prueba.
3. En Credenciales crea un ID de cliente de OAuth de tipo **App de escritorio** y descarga el JSON.
4. Guarda ese archivo como `~/.config/lyric-video/google-client.json`.
5. Corre `lyric-video youtube-login` y acepta el permiso en su navegador.

Si el permiso caduca, repite solo el paso 5. La miniatura propia exige un canal verificado por teléfono. La subida está probada contra un servidor que imita a YouTube, no contra YouTube: quita esta frase después de la primera subida real.
