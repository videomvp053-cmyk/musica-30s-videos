# TikTok e Instagram — mismos vídeos que en YouTube

Se ejecuta DESPUÉS de que el vídeo esté publicado en YouTube y anotado en su registro.md.

## Estado de las cuentas
Solo se publica donde pone **activa: sí**. Si pone «no», sáltatela sin avisar ni anotar error.

| Canal | Red | Usuario | Vía en Zapier | connection_id | Cuenta o channelId | activa |
|---|---|---|---|---|---|---|
| En 30 Segundos | Instagram | pendiente | Instagram for Business, publish_video | pendiente | pendiente | no |
| En 30 Segundos | TikTok | pendiente | Buffer, update (Add to Buffer) | pendiente | pendiente | no |
| Ojo al Engaño | Instagram | pendiente | Instagram for Business, publish_video | pendiente | pendiente | no |
| Ojo al Engaño | TikTok | pendiente | Buffer, update (Add to Buffer) | pendiente | pendiente | no |

## Pasos
1. Usa el mismo archivo mp4 (enlace raw.githubusercontent.com en main). No lo descargues de YouTube.
2. Antes de publicar, consulta con inspect_zapier_actions los campos exactos de la acción y comprueba que la cuenta de destino es la del canal correcto. Si no coincide, no publiques.
3. Texto: el gancho del título (sin #shorts), 1-2 frases de la descripción, la pregunta final y 3-5 hashtags del tema. Sin «suscríbete» ni menciones a YouTube Shorts.
4. TikTok: publicación automática e inmediata, no recordatorio ni borrador.
5. Comprueba primero en redes/registro-redes.md que ese vídeo no esté ya en esa red. Tras publicar, apúntalo y haz push.
6. Un fallo aquí no afecta a YouTube: anótalo como «error: motivo» y no reintentes sin comprobar que no se publicó.
