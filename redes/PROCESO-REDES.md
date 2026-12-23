# TikTok e Instagram — mismos vídeos que en YouTube

Se ejecuta DESPUÉS de que el vídeo esté publicado en YouTube y anotado en su registro.md.

## Estado de las cuentas
Solo se publica donde pone **activa: sí**. Si pone «no», sáltatela sin avisar ni anotar error.

| Canal | Red | Usuario | Vía en Zapier | connection_id | Cuenta o channelId | activa |
|---|---|---|---|---|---|---|
| En 30 Segundos | Instagram | pendiente | Instagram for Business, por pasos (ver abajo) | pendiente | pendiente | no |
| En 30 Segundos | TikTok | pendiente | Buffer, update (Add to Buffer) | pendiente | pendiente | no |
| Ojo al Engaño | Instagram | ojoalengano | Instagram for Business, por pasos (ver abajo) | 02bdc86a-0ef9-8183-85df-c346d5df49ea | 17841473416836616 | **sí** |
| Ojo al Engaño | TikTok | pendiente | Buffer, update (Add to Buffer) | pendiente | pendiente | no |

## Pasos
1. Usa el mismo archivo mp4 (enlace raw.githubusercontent.com en main). No lo descargues de YouTube.
2. Antes de publicar, consulta con inspect_zapier_actions los campos exactos de la acción y comprueba que la cuenta de destino es la del canal correcto. Si no coincide, no publiques.
3. Texto: el gancho del título (sin #shorts), 1-2 frases de la descripción, la pregunta final y 3-5 hashtags del tema. Sin «suscríbete» ni menciones a YouTube Shorts.
4. TikTok: publicación automática e inmediata, no recordatorio ni borrador.
5. Comprueba primero en redes/registro-redes.md que ese vídeo no esté ya en esa red. Tras publicar, apúntalo y haz push.
6. Un fallo aquí no afecta a YouTube: anótalo como «error: motivo» y no reintentes sin comprobar que no se publicó.

## Instagram: publicar por pasos
NO uses la acción publish_video: Instagram tarda unos 2-6 minutos en procesar y Zapier corta a los 3 (comprobado el 2026-12-23). Usa la petición directa a la API, con selected_api `InstagramBusinessCLIAPI`, action `_zap_raw_request` y el connection_id de la tabla. CUENTA = columna «Cuenta o channelId». Los GET van con execute_zapier_read_action (tool_name `instagram_for_business_make_api_get_request`) y los POST con execute_zapier_write_action (tool_name `instagram_for_business_make_api_mutating_request`), siempre con fail_on_errors false.
1. GET `https://graph.facebook.com/v21.0/CUENTA` con fields `id,username`: el usuario debe ser el de la tabla. Si no, para.
2. GET `https://graph.facebook.com/v21.0/CUENTA/media` con fields `id,caption,permalink,timestamp`: el vídeo no debe estar ya publicado.
3. POST `https://graph.facebook.com/v21.0/CUENTA/media` con querystring media_type `REELS`, share_to_feed `true`, video_url (enlace raw) y caption. Devuelve un id (ID_SUBIDA).
4. Cada 60 segundos, GET `https://graph.facebook.com/v21.0/ID_SUBIDA` con fields `status_code,status`, hasta `FINISHED` (máximo 15 minutos). Con `ERROR` o si se agota el tiempo, anótalo y no publiques.
5. POST `https://graph.facebook.com/v21.0/CUENTA/media_publish` con creation_id = ID_SUBIDA. UNA sola vez. Si la respuesta es dudosa, repite el paso 2 antes de volver a intentarlo.
6. Repite el paso 2, copia el permalink en redes/registro-redes.md y haz push.
