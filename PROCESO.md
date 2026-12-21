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
4. Escribe el guion como JSON en `guiones/AAAA-MM-DD-HHMM-slug.json` (ver formato en `herramientas/render.py`): 5-7 escenas, 28-35 s en total, primera escena = gancho fuerte, última = llamada a comentar/seguir. Títulos en MAYÚSCULAS y cortos (máx. ~14 caracteres por línea). Usa `paleta` 0-3 rotando. `tono_hz` solo si el tema es sonido/música.
5. Renderiza: `python3 herramientas/render.py guiones/X.json videos/X.mp4` (requiere `pip install --break-system-packages cairocffi`). Revisa 3-4 fotogramas con ffmpeg para comprobar que el texto cabe y no hay cuadros vacíos (no uses emojis en el vídeo).
6. `git add`, commit y `git push` a `main`.
7. Sube a YouTube con Zapier (acción YouTube «Upload Video», `youtube_upload_video`):
   - video: `https://raw.githubusercontent.com/videomvp053-cmyk/musica-30s-videos/main/videos/X.mp4`
   - title: gancho + 1 emoji + `#shorts` y un hashtag del tema (máx. 100 caracteres)
   - description: 2-3 frases con el dato y una pregunta para comentar, + 3 hashtags
   - tags: 5-8 etiquetas · privacy_status: **public** · made_for_kids: false · default_language y default_audio_language: es · notify_subscribers: true
8. Añade una fila a `registro.md` (fecha, hora, tema, formato, título, ID) y haz push.
9. Si algo falla (render, push o subida), no publiques a medias: informa del error.
