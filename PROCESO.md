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
> **SUBIDA (desde el 28 dic 2026): sigue `SUBIDA.md`, en la raíz. Los vídeos nuevos van a `cola.md` y se suben por la mañana. Eso sustituye a los pasos de subida, registro y redes de este archivo; los datos de conexión, título, descripción y etiquetas siguen valiendo.**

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
   - **Arranque (obligatorio desde el 29 dic 2026; manda sobre «Aprendizajes semanales»):**
     a) La acción empieza antes de 0,5 s: algo grande cae, choca, crece o se llena. Un título con un dibujo quieto no vale. Los fotogramas de 0, 1,5 y 3 s tienen que verse claramente distintos.
     b) La pregunta y sus dos opciones se leen en el primer fotograma.
     c) No enseñes la respuesta en los 5 primeros segundos ni pongas antes un sello o texto que la adelante. La respuesta sale entre el segundo 6 y el 14, y después queda otra cosa por descubrir.
     d) Entre 0 y 10 s, nada de pantallas de espera quietas: la cuenta atrás va con la escena en marcha.
5. Mira como mínimo 6 fotogramas, siempre incluidos los de 0, 1,5 y 3 s: texto sin cortar, dibujo reconocible, sin huecos vacíos. Compáralos con los del último vídeo de `videos/`: si parecen el mismo, rehazlo.
6. `git add`, commit y `git push` a `main`.
7. Sube a YouTube con Zapier (acción YouTube «Upload Video», `youtube_upload_video`), SIEMPRE con connection_id `027c46e5-5d78-8bdb-b030-7e1721bd2b59` (hay otro canal conectado) y comprobando antes con find_channel que es el canal UCw6eO2O_hbIeQRH0L0mzEyw:
   - video: `https://raw.githubusercontent.com/videomvp053-cmyk/musica-30s-videos/main/videos/X.mp4`
   - title: gancho + 1 emoji + `#shorts` y un hashtag del tema (máx. 100 caracteres)
   - description: 2-3 frases con el dato y una pregunta para comentar, + 3 hashtags
   - tags: 5-8 etiquetas · privacy_status: **public** · made_for_kids: false · default_language y default_audio_language: es · notify_subscribers: true
8. Añade una fila a `registro.md` (fecha, hora, tema, formato, título, ID) y haz push.
9. Si algo falla (render, push o subida), no publiques a medias: informa del error.
10. Cuando el vídeo ya esté en YouTube y en registro.md, sigue `redes/PROCESO-REDES.md` (carpeta en la raíz del repositorio) para publicar el mismo vídeo en las cuentas de TikTok e Instagram de ESTE canal que estén activas. Las no activas se saltan. En `redes/registro-redes.md` añade una fila por vídeo nuevo, con «pendiente» en las redes no activas.

## Nicho: qué atrae ahora
(Revisión 27 dic 2026 · búsqueda en YouTube de Shorts en español de los últimos 21 días ordenada por vistas, con la API de YouTube Data.)
- Qué atrae: los «¿Por qué…?» que explican un mecanismo por dentro y contradicen lo que crees: «El mosquito no te clava una aguja: te clava seis» (Mind Spark, 3,5 M), «¿Por qué los coches de carreras llevan ruedas lisas?» (Abrelo y mira, 4,5 M), «¿Por qué casi nunca hay fuegos artificiales azules?» (Tío Astuto, 1,6 M), «Qué animal actual podría derrotar a un dinosaurio» (Margen Cero, 1,4 M). Patrón: afirmación sorprendente en el título y el objeto dibujado por dentro, paso a paso.
- Nuestros datos coinciden: lo que mejor va son las preguntas con dos opciones (Venus día/año, Groenlandia/África).
- Probar esta semana (ideas y diseño propios): 1) animales «por dentro», con el mecanismo animado (lengua del camaleón, ojo del búho que no gira); 2) «¿por qué tiene esta forma?» de objetos cotidianos (ventanas redondas de los aviones, hexágonos de las colmenas); 3) un «¿quién ganaría / qué es más…?» de escala entre animales o planetas, respondido con datos.
- Descartar por ahora: mitos de historia que necesitan contexto (vikingos: 413 vistas a las 45 h) y «¿sabías que…?» lineales sin pregunta (zanahorias: 797).
- Nicho actual (curiosidades) sin cambios: solo hay 1 semana de datos.
- Fuentes: API de YouTube Data (vídeos AfYbZDkgdDE, JdeOLh5t65k, zxh4OuDChZI, 8ZLxxvCMGlI, 0MD-C4aVInY); Metricool, «Tendencias de YouTube en 2026» (metricool.com/es/tendencias-youtube/).

## Aprendizajes semanales
(Semana 21-27 dic 2026: 8 vídeos, 7.952 vistas, 8 suscriptores.)
- Todos los vídeos se quedan entre ~800 y ~1.250 vistas: el feed los prueba y no los empuja más. Hay que mejorar retención e interacción (1,1 likes y 0,03 comentarios por cada 100 vistas, muy bajo).
- Mejores: quiz de Venus (1.253 vistas, 1,7 likes/100, 1 comentario) y Groenlandia vs África (1.251, 1 comentario). Peores: vikingos (413 a las 45 h) y zanahorias (797). Cosquillas va a buen ritmo (854 en 21 h), pero solo tiene 0,2 likes/100.
- Potenciar, con ángulos nuevos: preguntas que el espectador puede contestar (A o B, cuál es más…): espacio a escala, mapas que comparan otros países u océanos, animales con un mecanismo sorprendente.
- Evitar: datos planos sin pregunta y temas que necesitan mucha explicación antes del giro.
- Títulos: pregunta cerrada con dos opciones o afirmación con cifra, de menos de 60 caracteres antes de los hashtags.
- Retención: gancho de 1,5 s o menos que prometa una respuesta; pausa de 1-2 s con «¿tú qué dices?» antes de revelar; respuesta al final para que el vídeo enganche con el principio (bucle); 25-35 s.
- Comentarios: termina pidiendo una respuesta de una palabra (como «escribe DÍA o AÑO», que es lo único que ha traído comentarios).
- Variedad: cada vídeo tiene tema, formato y diseño distintos de los últimos 5. Nunca repitas un vídeo: repite solo el tipo de pregunta, con otro tema.
