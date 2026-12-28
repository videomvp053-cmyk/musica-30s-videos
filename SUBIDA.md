# Subida a YouTube (los DOS canales) — vigente desde el 28 dic 2026

Este archivo manda sobre los pasos de subida de los dos PROCESO.md.

## Por qué
Del 24 al 27 dic fallaron 6 subidas de tarde. Datos: el enlace de GitHub responde 200; ninguna subida hecha hacia las 13:3x ha fallado; las de 19:2x-20:5x dan 429; tras varios reintentos sale «throttled without retry».
- Límite confirmado en la ayuda de Zapier: plan gratuito = 5 subidas a YouTube cada 24 h, sumando los dos canales.
- Hipótesis (sin confirmar): además hay un cupo diario de YouTube compartido, que se renueva a medianoche del Pacífico (09:00 en España) y por la tarde está agotado. Los reintentos parecen gastar el límite de Zapier.
- 28 dic: a las 09:39 «throttled»; a las 12:39, dos subidas correctas con publishAt puesto. Por eso se quitó la pasada de las 09:38.

## Reglas
1. Se CREA por la tarde y se SUBE a mediodía (12:38, con segunda pasada a las 14:38). Cada vídeo terminado va a `cola.md`.
2. Máximo 5 intentos de subida al día (el límite de Zapier) entre los dos canales, contando los fallidos. Se anotan en «Intentos» de `cola.md`.
3. Un solo intento por vídeo y ejecución. Al primer 429 o «throttled», PARA: no reintentes ni sigas con el siguiente.
4. No esquives el límite con peticiones directas a la API para subir, ni con otra cuenta.
5. Antes de subir, mira la lista de subidas del canal para no duplicar. Los vídeos privados o programados pueden no salir en ella: mira también el ID en `cola.md`.
6. Haz push de `cola.md` después de cada subida, no al final.

## Tarea de la mañana (publicador)
1. `git pull`. Lee `cola.md`. Toca subir los vídeos cuya fecha y hora sean hoy y sigan en «pendiente» (y los atrasados, reasignados al primer hueco libre).
2. Conexión y canal. Comprueba con find_channel antes de subir; si no coincide, no subas:
   - En 30 Segundos: connection_id `027c46e5-5d78-8bdb-b030-7e1721bd2b59` → UCw6eO2O_hbIeQRH0L0mzEyw
   - Ojo al Engaño: connection_id `0221405f-c771-8376-8321-71ed7d12f079` → UCZ1qs029uNQ9EXTi1HqkeEg
3. Sube con execute_zapier_write_action (selected_api `YouTubeV4CLIAPI`, action `upload_video`, tool_name `youtube_upload_video`), con el enlace raw del archivo y los textos de `cola.md`: privacy_status `private`, publish_at = su hora de hoy en ISO con zona (p. ej. `2026-12-28T13:33:00+01:00`), made_for_kids false, category_id 27, default_language y default_audio_language es, notify_subscribers true.
4. Comprueba con GET `https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id=ID` y el connection_id del canal que `publishAt` ha quedado puesto. Si no, no pasa nada: la tarea de su hora lo hará público.
5. En `cola.md` pon estado «subido» y el ID. Push.

## Tareas de hora punta (13:33, 19:17, 20:33)
A. PUBLICAR lo que toca ahora en su canal, según `cola.md`:
   - Estado «subido»: comprueba que ya es público. Si sigue privado, hazlo público con PUT `https://www.googleapis.com/youtube/v3/videos?part=status`, body `{"id":"ID","status":{"privacyStatus":"public","selfDeclaredMadeForKids":false}}` (action `_zap_raw_request`, tool_name `youtube_make_api_mutating_request`, connection_id del canal).
   - Estado «pendiente» (falló la mañana): UN intento directo como público, si quedan intentos. Si falla, sigue pendiente y pasa al primer hueco libre.
   - Después, añade la fila al registro.md del canal y marca «publicado».
   - Instagram, TikTok e historia con `redes/PROCESO-REDES.md`. Si YouTube ha fallado, publica igual en las redes (el fallo de YouTube no las bloquea) y anótalo en registro-redes.md, para no repetirlas cuando suba a YouTube.
B. CREAR un vídeo nuevo con el PROCESO.md del canal, sin subirlo: push del mp4 y entrada completa en `cola.md`, en el primer hueco libre de ese canal. Si el canal ya tiene 4 vídeos o más en cola sin publicar, no crees otro.

## Huecos
En 30 Segundos: 13:33 y 20:33. Ojo al Engaño: 19:17. (Si la revisión semanal cambia el reparto, valen los horarios de las tareas; máximo 4 vídeos al día en total.)
