# Proceso para cada vídeo — canal «Ojo al Engaño»

Segundo canal de YouTube de Naiara. ID UCZ1qs029uNQ9EXTi1HqkeEg (@ojoalengano). Shorts de ilusiones ópticas y retos visuales en español, 20-35 s, sin voz, originales y dibujados por código.

**Conexión de Zapier de este canal: `0221405f-c771-8376-8321-71ed7d12f079` («YouTube #2»).** La conexión por defecto es la de OTRO canal («En 30 Segundos»). Pasa SIEMPRE `connection_id`.

## Prioridad: monetizar con contenido auténtico
YouTube no monetiza vídeos que parezcan hechos con plantilla. Por eso:
- **Escribe un programa nuevo para cada vídeo** en `codigo/AAAA-MM-DD-slug.py`. Los anteriores sirven para aprender la técnica, no para cambiarles el texto.
- Cambia respecto a los 5 últimos vídeos: ilusión, composición, paleta, ritmo, música y estructura. No siempre cuenta atrás, ni siempre «A o B», ni siempre la misma llamada final.
- Lo que se mantiene es la marca: tipografías Anton y DM Sans, y el naranja (0.95, 0.27, 0.13) como acento.
- **Enseña el porqué** en una frase sencilla y correcta. Si la causa se discute, dilo («se cree que…»).
- **Demuestra el engaño en pantalla** (quitar el fondo, unir las piezas, superponer una regla). Nunca hagas trampa: lo que se dice igual debe ser igual en el código.

## Ideas (no repetir ilusión; ver registro.md)
Tamaño: Ebbinghaus, Ponzo, Müller-Lyer, Delboeuf, Jastrow, vertical-horizontal. Líneas: Zöllner, Hering, pared de café, Poggendorff. Luz y color: contraste simultáneo de color, White, Munker, bandas de Mach, rejilla de Hermann, Cornsweet. Movimiento: phi, movimiento biológico por puntos, rueda de carro, barrera, efecto estela (Ternus), cicloides. Atención: contar objetos, encontrar el distinto, cambio que no ves, memoria visual. Forma: triángulo de Kanizsa, cubo de Necker, figura y fondo, objetos imposibles.
Dibuja la versión propia del principio. No copies obras, fotos ni versiones famosas de un autor (p. ej. las serpientes de Kitaoka, el tablero de Adelson o grabados de Escher).

## Seguridad
Sin destellos ni parpadeos de más de 2 por segundo en zonas grandes, ni franjas de alto contraste a pantalla completa en movimiento. Nada de hipnosis, diagnósticos ni «si ves esto, tienes…». Nada de política, religión, salud, personas reales ni noticias.

## Pasos
> **SUBIDA (desde el 28 dic 2026): sigue `SUBIDA.md`, en la raíz. Los vídeos nuevos van a `cola.md` y se suben por la mañana. Eso sustituye a los pasos 2 (parar si ya hay vídeo hoy), de subida, registro y redes de este archivo; los datos de conexión, título, descripción y etiquetas siguen valiendo.**

1. Clona el repositorio y lee `ojo-al-engano/registro.md` y, si existe, «Aprendizajes semanales» al final de este archivo.
2. Si en registro.md ya hay un vídeo publicado hoy a partir de las 15:00, para: la tarea diaria publica solo 1. (El estreno del 2026-12-22 a las 10:13 no cuenta: ese día también toca vídeo por la tarde.)
3. Elige la ilusión y verifica nombre y explicación con búsqueda web.
4. Escribe el programa: 1080x1920, 30 fps, H.264 yuv420p, música original sintetizada (cairocffi + numpy + ffmpeg; `pip install --break-system-packages cairocffi`). Gancho legible en el primer fotograma. Textos y elementos importantes dentro de x 75-900 e y 180-1500, porque la interfaz de Shorts tapa el resto.
5. Revisa como mínimo 6 fotogramas mirándolos: texto que no se corta, sin restos de dibujo, y que la ilusión se nota. Comprueba por píxeles lo que se afirma igual. Compáralo con los últimos vídeos: si parece el mismo, cámbialo.
6. Guarda el vídeo en `ojo-al-engano/videos/AAAA-MM-DD-slug.mp4`, commit y push a main.
7. Comprueba el canal: `find_channel` con el `connection_id` de arriba debe devolver el ID UCZ1qs029uNQ9EXTi1HqkeEg. Si no, NO subas nada y anota el error.
8. Sube con `execute_zapier_write_action` (selected_api `YouTubeV4CLIAPI`, action `upload_video`, tool_name `youtube_upload_video`, ese `connection_id`):
   - video: `https://raw.githubusercontent.com/videomvp053-cmyk/musica-30s-videos/main/ojo-al-engano/videos/X.mp4`
   - title: gancho honesto + 1 emoji + `#shorts` (máx. 100 caracteres) · description: 2-3 frases con el porqué, una pregunta y 3 hashtags · tags: 5-8
   - privacy_status public · made_for_kids false · category_id 27 (Educación) · default_language y default_audio_language es · notify_subscribers true
9. Añade la fila a registro.md y haz push. Si la subida da error, comprueba antes de reintentar que el vídeo no esté ya en el canal, para no duplicarlo.
10. Cuando el vídeo ya esté en YouTube y en registro.md, sigue `redes/PROCESO-REDES.md` (carpeta en la raíz del repositorio) para publicar el mismo vídeo en las cuentas de TikTok e Instagram de ESTE canal que estén activas. Las no activas se saltan. En `redes/registro-redes.md` añade una fila por vídeo nuevo, con «pendiente» en las redes no activas.

## Nicho: qué atrae ahora
(Revisión 27 dic 2026 · búsqueda en YouTube de Shorts en español de ilusiones y retos visuales de los últimos 21 días, con las vistas de la API de YouTube Data.)
- Qué atrae: retos en los que el espectador HACE algo con la vista o con el cuerpo. «Vas a ver colores que NO EXISTEN (mira el punto 20 segundos)» (Ahoralosabes3D, 645 K y 591 comentarios en 6 días, postimagen); «Tu mano se va a retorcer» y otros de efecto posterior del movimiento (IlusioLab, 51-238 K); «No puedes tapar esta palabra con un dedo» (6,3 K).
- Lo que menos: los retos A/B estáticos de 10-13 s (CuriosoMundoEspañol, 5-7 K y casi sin likes). «Encuentra la N entre las M» tiene pocas vistas (4 K) pero un 3 % de likes y 32 comentarios.
- Probar esta semana (escena y diseño propios): 1) postimagen de color: mirar un punto en una escena con colores complementarios y verla «colorearse» cuando pasa a gris, explicando la fatiga de los conos; 2) punto ciego: tapa un ojo y una figura desaparece, con un escenario propio; 3) efecto cascada (posterior del movimiento) suave, sin franjas de alto contraste a pantalla completa y cumpliendo la sección Seguridad.
- Descartar: cuentos con personajes y diálogos antes de la ilusión (Jastrow con ratones: 320 vistas a las 39 h) y A/B estático sin participación. Nada de «frecuencias», hipnosis ni «si ves X, tienes…».
- Nicho actual (ilusiones ópticas) sin cambios: solo hay 1 semana de datos.
- Fuentes: API de YouTube Data (vídeos OfKmRMmOfSE, dD9GLXYXoGQ, EaA-jDLXDtg, ht163ae1phk, RXJOhsPAfXI, eUYstVmikXI); Metricool, «Tendencias de YouTube en 2026» (metricool.com/es/tendencias-youtube/).

## Aprendizajes semanales
(Semana 22-27 dic 2026: 5 vídeos, 5.568 vistas, 8 suscriptores.)
- Los 4 vídeos de más de 48 h tienen entre 1.262 y 1.393 vistas: el mismo techo que «En 30 Segundos». Hay que subir la retención y la interacción.
- Mejor interacción: par de Tusi (1,8 likes/100: el movimiento hipnótico funciona) y contraste A/B (4 comentarios: los únicos del canal, porque pide responder). Munker tiene más vistas (1.393) pero solo 0,3 likes/100. El peor es Jastrow contado con dos ratones (320 a las 39 h).
- Potenciar, con ilusiones nuevas: movimiento llamativo y seguro, retos con una respuesta que se comenta (letra o número) y participación (mirar un punto, usar un dedo, alejar el móvil).
- Evitar: personajes, bocadillos e introducciones que retrasan la ilusión. La ilusión tiene que verse desde el primer fotograma.
- Ganchos y títulos: imperativo y promesa («Mira el punto 20 s…», «Cuenta cuántos…»), menos de 50 caracteres antes del emoji y #shorts.
- Retención: 20-30 s; reto → pausa para contestar → demostración en pantalla → final que invite a volver a mirar (bucle).
- Pide una respuesta concreta antes de dar la solución, y da la solución también dentro del vídeo, no solo en la descripción.
- Variedad: ilusión, paleta, música y estructura distintas de los últimos 5. Nunca repitas un vídeo.
