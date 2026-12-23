# Proceso para cada vídeo — canal «En 30 Segundos»

Canal de YouTube de Naiara (ID UCw6eO2O_hbIeQRH0L0mzEyw). Shorts de curiosidades en español, ~30 s, originales, hechos por Claude.

## Prioridad nº 1: MONETIZAR
El objetivo del canal es entrar en el Programa de Socios de YouTube. YouTube revisa a mano los canales y rechaza el contenido «inauténtico» (repetitivo o producido en serie). Por eso, en cada vídeo:
- **Aporta valor educativo real**: explica el porqué, no solo el dato. Cada guion debe enseñar algo concreto y verificable.
- **Nunca copies la estructura del vídeo anterior**: varía el número de escenas, el orden (gancho-dato-giro / pregunta-pistas-respuesta / mito-realidad), la longitud de las frases y la llamada final.
- **Gancho en los 2 primeros segundos** (pregunta o afirmación sorprendente) y un giro final que invite a comentar.
- **Títulos honestos**: atractivos pero sin engañar (el clickbait falso penaliza).
- Sin material de terceros: ni música, ni imágenes, ni textos copiados.
- Mira registro.md: si un tema tiene muchas visitas, repite el TEMA con otro ángulo, nunca el mismo vídeo.

## Pasos
1. Clona este repo y lee `registro.md` para no repetir temas. Si existe la sección «Aprendizajes semanales» (al final), síguela al elegir tema, gancho y título.
2. **Elige tema y formato**, rotando para que el canal no sea repetitivo (requisito de monetización de YouTube):
   - Temas: música, ciencia, historia, cuerpo humano, animales, idiomas/palabras, espacio, inventos, geografía, comida. No más de 2 vídeos seguidos del mismo tema.
   - Formatos: "¿sabías que…?", dato sorprendente con cifra grande, quiz (pregunta + respuesta al final), comparación A vs B, mito vs realidad.
   - Prohibido: política, religión, salud/medicina, personas reales vivas, sucesos o noticias, nada que no se pueda verificar.
3. **Verifica cada dato con búsqueda web** (al menos una fuente fiable). Si algo no se puede confirmar, cambia de tema.
4. **Diseño propio para cada vídeo.** Escribe un programa nuevo en `guiones/AAAA-MM-DD-HHMM-slug.py` que DIBUJE el tema (el animal, el mapa, el objeto, la comparación a escala, el mecanismo en movimiento…), no solo texto sobre un fondo. `herramientas/render.py` sirve únicamente como referencia técnica (audio, tipografías, envío a ffmpeg): no lo uses para generar el vídeo, porque daría vídeos con la misma plantilla y YouTube no los monetiza.
   - 1080x1920, 30 fps, H.264 yuv420p, 25-40 s, música original sintetizada y distinta (`pip install --break-system-packages cairocffi`).
   - Primer fotograma = gancho ya legible. Algo se mueve o cambia cada 2-3 segundos.
   - Respecto a los 5 últimos vídeos cambia: composición, paleta, ritmo, música, estructura y llamada final. Marca fija: tipografías Anton y DM Sans.
   - Texto y elementos importantes dentro de x 75-900 e y 180-1500 (la interfaz de Shorts tapa el resto).
   - Sin destellos rápidos. No dibujes personajes, logotipos ni obras de otros.
5. Mira como mínimo 6 fotogramas: texto sin cortar, dibujo reconocible, sin huecos vacíos. Compáralos con los del último vídeo de `videos/`: si parecen el mismo, rehazlo.
6. `git add`, commit y `git push` a `main`.
7. Sube a YouTube con Zapier (acción YouTube «Upload Video», `youtube_upload_video`), SIEMPRE con connection_id `027c46e5-5d78-8bdb-b030-7e1721bd2b59` (hay otro canal conectado) y comprobando antes con find_channel que es el canal UCw6eO2O_hbIeQRH0L0mzEyw:
   - video: `https://raw.githubusercontent.com/videomvp053-cmyk/musica-30s-videos/main/videos/X.mp4`
   - title: gancho + 1 emoji + `#shorts` y un hashtag del tema (máx. 100 caracteres)
   - description: 2-3 frases con el dato y una pregunta para comentar, + 3 hashtags
   - tags: 5-8 etiquetas · privacy_status: **public** · made_for_kids: false · default_language y default_audio_language: es · notify_subscribers: true
8. Añade una fila a `registro.md` (fecha, hora, tema, formato, título, ID) y haz push.
9. Si algo falla (render, push o subida), no publiques a medias: informa del error.
10. Cuando el vídeo ya esté en YouTube y en registro.md, sigue `redes/PROCESO-REDES.md` (carpeta en la raíz del repositorio) para publicar el mismo vídeo en las cuentas de TikTok e Instagram de ESTE canal que estén activas. Las no activas se saltan. En `redes/registro-redes.md` añade una fila por vídeo nuevo, con «pendiente» en las redes no activas.
