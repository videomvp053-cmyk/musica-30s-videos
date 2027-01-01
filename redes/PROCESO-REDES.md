# TikTok e Instagram — mismos vídeos que en YouTube

Se ejecuta DESPUÉS de que el vídeo esté publicado en YouTube y anotado en su registro.md.

## Estado de las cuentas
Solo se publica donde pone **activa: sí**. Si pone «no», sáltatela sin avisar ni anotar error.

| Canal | Red | Usuario | Vía en Zapier | connection_id | Cuenta o channelId | activa |
|---|---|---|---|---|---|---|
| En 30 Segundos | Instagram | en30segundos__ | Buffer (ver abajo) | 02943c85-c898-8089-b086-7230f4060d8b | 6b2bd73701be4a856cc875f5 | **sí** |
| En 30 Segundos | TikTok | en30segundos___ (tres guiones bajos) | Buffer (ver abajo) | 02943c85-c898-8089-b086-7230f4060d8b | 6b2c13d901be4a856cccdcd7 | **sí** |
| Ojo al Engaño | Instagram | ojoalengano | Instagram for Business, por pasos (ver abajo) | 02bdc86a-0ef9-8183-85df-c346d5df49ea | 17841473416836616 | **sí** |
| Ojo al Engaño | TikTok | ojoalengano | Buffer (ver abajo) | 02943c85-c898-8089-b086-7230f4060d8b | 6b2c129101be4a856cccc0b3 | **sí** |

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

## Buffer: Instagram de En 30 Segundos y los dos TikTok
Acción con execute_zapier_write_action: selected_api `BufferCLIAPI`, action `update`, tool_name `buffer_add_to_queue`, connection_id de la tabla. params: organizationId `6b2bd569b83a6dc94bcc86b6`, channelId de la tabla, method `share_now`, dynamic_properties con `video` (enlace raw), `text`, `ig_post_type` `reels`, `ig_share_to_feed` true y `scheduling_type` `direct`. Para TikTok (comprobado el 2026-12-23), dynamic_properties solo lleva `attachment` `video`, `video`, `text` y `scheduling_type` `direct`; el enlace sale en `service_link` de la acción `sent`.
- UNA sola llamada por publicación. Que la respuesta diga «sent» no significa que haya salido.
- Comprueba a los 3-5 minutos con execute_zapier_read_action, action `sent` (organizationId y channelId): el elemento debe tener `sent_at` y `service_update_id`. Si no, mira la acción `queue` antes de repetir nada.
- El 2027-01-01 TikTok tardó 21 minutos en salir (lo normal son 3). Si sigue en `queue` sin error, NO lo reenvíes: vuelve a mirar más tarde.

## Historia de Instagram (obligatoria con cada vídeo nuevo)
Naiara pidió (23 dic 2026) una historia que promocione cada vídeo, en la cuenta de su canal.
1. Cuando el Reel esté publicado, crea el avance: `python3 herramientas/historia.py VIDEO historias/AAAA-MM-DD-slug.mp4 --color HEX --arriba "GANCHO CORTO"`. Color: el acento del vídeo. El texto de arriba cambia cada vez (una pregunta de 2-4 palabras en mayúsculas), no siempre «NUEVO VÍDEO». Ajusta --inicio y --dur (7-12 s) para que NO se vea la respuesta.
2. Mira 2 fotogramas: texto entero y sin desvelar el final. Haz push.
3. Publícala con el enlace raw:
   - En 30 Segundos: Buffer, igual que arriba, con dynamic_properties `ig_post_type` `story`, `attachment` `video`, `video` y `scheduling_type` `direct` (sin texto).
   - Ojo al Engaño: por pasos, con media_type `STORIES` y video_url, sin caption ni share_to_feed. Las historias no salen en CUENTA/media: compruébalas en `CUENTA/stories`.
4. Anótala en redes/registro-redes.md.

## Orden
YouTube → Reel de Instagram → TikTok (si está activo) → historia. Todo en la misma ejecución.
