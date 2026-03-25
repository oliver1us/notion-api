## Notion API - Integración de archivos y videos (FastAPI)

Este servicio expone dos endpoints HTTP para subir archivos (multipart upload) y para adjuntar videos externos a una página de Notion. Se migró a FastAPI para simplificar la API y permitir pasar `page_id` por petición (no hace falta fijarlo en el código).

Resumen rápido
- Lenguaje: Python
- Framework: FastAPI
- Servidor ASGI: Uvicorn
- Cliente HTTP: requests
- Archivos relevantes:
  - `app.py` - servidor FastAPI y endpoints
  - `notion_client.py` - funciones que interactúan con la API de Notion
  - `file_utils.py` - utilidades para guardar y dividir archivos (compatible con FastAPI `UploadFile`)
  - `config.py` - configuración y constantes

Requisitos
- Python 3.8+
- Dependencias en `requirements.txt` (FastAPI stack y requests)

Instalación rápida

1. Crear/activar un entorno virtual e instalar dependencias:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configurar variables de entorno (recomendado):

```bash
export NOTION_TOKEN="tu_notion_token_aqui"
# NOTION_PAGE_ID ya no es obligatorio porque el endpoint acepta page_id en cada petición
```

Ejecutar la aplicación

```bash
# Ejecuta con uvicorn (FastAPI)
uvicorn app:app --host 0.0.0.0 --port 5050 --reload
```

Contratos y criterios
- Entrada / Salida:
  - POST /upload: multipart/form-data con `file` y `page_id`.
  - POST /video: JSON con `video_url` y `page_id`.
- Modo de fallo: devuelve códigos HTTP 400 para errores del cliente (parámetros faltantes / validación) y 500 para errores del servidor.

Endpoints

### POST /upload

Descripción: sube un archivo a Notion usando la API de uploads multipart y lo adjunta como un bloque `file` en la página indicada por `page_id`.

Request:
- Content-Type: multipart/form-data
- Campos:
  - `file` (archivo a subir)
  - `page_id` (string) — id de la página a la que se adjuntará el archivo

Validaciones y comportamiento:
- Si no se envía `file` o el nombre de archivo está vacío, responde 400.
- El archivo se guarda temporalmente en un directorio del sistema.
- Se divide en partes con tamaño `CHUNK_SIZE` (por defecto 10 MB en `config.py`) usando `file_utils.split_file`.
- Se crea un upload multipart en Notion, se envían partes, se completa el upload y se adjunta el archivo a la página indicada.

Responses:
- 200 OK (éxito):

```json
{
  "status": "ok",
  "file_upload_id": "<upload_id>"
}
```

- 400 Bad Request (ejemplo):

```json
{ "detail": "Nombre de archivo vacío" }
```

- 500 Internal Server Error (ejemplo):

```json
{ "detail": "detalle del error" }
```

Ejemplo con curl:

```bash
curl -X POST \
  -F "file=@/ruta/al/video.mp4" \
  -F "page_id=tu_pagina_id" \
  http://localhost:5050/upload
```

### POST /video

Descripción: añade un bloque `video` externo (tipo `external`) a la página de Notion indicada por `page_id`.

Request:
- Content-Type: application/json
- Body: `{ "video_url": "https://...", "page_id": "<id>" }`

Validaciones y comportamiento:
- Requiere `video_url` y `page_id` en el JSON del body.
- Valida que la URL comience con `https://` (si no, responde 400).

Responses:
- 200 OK (éxito):

```json
{
  "status": "ok",
  "video_url": "https://..."
}
```

- 400 Bad Request (ejemplo):

```json
{ "detail": "La URL debe ser HTTPS" }
```

- 500 Internal Server Error (ejemplo):

```json
{ "detail": "detalle del error" }
```

Ejemplo con curl:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"video_url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ","page_id":"tu_pagina_id"}' \
  http://localhost:5050/video
```

Detalles técnicos (archivos principales)

- `app.py`:
  - Define los endpoints FastAPI `/upload` y `/video`.
  - Orquestra el flujo: guardado temporal -> split -> create upload -> send parts -> complete -> attach.

- `file_utils.py`:
  - `save_to_temp_dir(file_storage)` guarda el archivo recibido por FastAPI `UploadFile` (o Flask FileStorage) en un directorio temporal y devuelve `(temp_dir, file_path)`.
  - `split_file(filepath, chunk_size)` lee el archivo en binario y devuelve una lista de tuplas `(part_number, bytes)`.

- `notion_client.py`:
  - `create_file_upload(filename, number_of_parts)` crea el recurso de upload multipart en la API de Notion.
  - `send_part(upload_url, part_number, data)` envía una parte al `upload_url` proporcionado por Notion.
  - `complete_upload(upload_id)` notifica a Notion que todas las partes fueron enviadas.
  - `attach_file_to_page(page_id, file_upload_id)` adjunta el archivo subido como un bloque `file` a la página.
  - `attach_external_video(page_id, video_url)` agrega un bloque `video` con `external.url`.

Mejoras sugeridas
- Añadir manejo de reintentos y backoff en `send_part`.
- Hacer el envío de partes asíncrono o en background (celery / asyncio) para no bloquear el worker.
- Añadir tests unitarios y de integración (mockear `requests` para `notion_client`).

Licencia y uso
- Este repositorio es un ejemplo; asegúrate de proteger `NOTION_TOKEN` y usar HTTPS en producción.
## Notion API - Integración de archivos y videos

Este pequeño servicio expone dos endpoints HTTP para subir archivos (multipart upload) y para adjuntar videos externos a una página de Notion.

Resumen rápido
- Lenguaje: Python
- Microframework: Flask
- Cliente HTTP: requests
- Archivos relevantes:
  - `app.py` - servidor Flask y endpoints
  - `notion_client.py` - funciones que interactúan con la API de Notion
  - `file_utils.py` - utilidades para guardar y dividir archivos
  - `config.py` - configuración y constantes

Requisitos
- Python 3.8+ (o la versión de tu entorno)
- Dependencias en `requirements.txt`:
  - requests
  - flask
  - gdown

Instalación rápida

1. Crear/activar un entorno virtual e instalar dependencias:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configurar variables de entorno (recomendado):

```bash
export NOTION_TOKEN="tu_notion_token_aqui"
export NOTION_PAGE_ID="id_de_tu_pagina"
```

Si no configuras variables de entorno, `config.py` tiene valores por defecto (útiles para desarrollo, pero no para producción).

Ejecutar la aplicación

```bash
python app.py
```

Por defecto el servidor corre en `http://0.0.0.0:5050` (configurable en `config.py`).

Contratos y criterios
- Entrada / Salida:
  - POST /upload: acepta `multipart/form-data` con un campo `file` y devuelve JSON con `status` y `file_upload_id` en caso de éxito.
  - POST /video: acepta JSON `{"video_url": "https://..."}` y devuelve JSON con `status` y `video_url` en caso de éxito.
- Modo de fallo: devuelve códigos HTTP 400 para errores del cliente (parámetros faltantes / validación) y 500 para errores del servidor.

Endpoints

### POST /upload

Descripción: sube un archivo a Notion usando la API de uploads multipart de Notion y lo adjunta como un bloque `file` en la página configurada.

Request:
- Content-Type: multipart/form-data
- Campo: `file` (archivo a subir)

Validaciones y comportamiento:
- Si no se envía `file` o el nombre de archivo está vacío, responde 400.
- El archivo se guarda temporalmente en un directorio del sistema (usando `tempfile.TemporaryDirectory`).
- Se divide en partes con tamaño `CHUNK_SIZE` (por defecto 10 MB en `config.py`) usando `file_utils.split_file`.
- Se llama a `notion_client.create_file_upload` para generar un `upload_id` y un `upload_url` (modo multipart).
- Se envían las partes con `notion_client.send_part`.
- Se completa el upload con `notion_client.complete_upload(upload_id)`.
- Finalmente se adjunta el archivo a la página con `notion_client.attach_file_to_page(page_id, upload_id)`.
- El directorio temporal se limpia automáticamente al terminar (incluso en `finally`).

Responses:
- 200 OK (éxito):

```json
{
  "status": "ok",
  "file_upload_id": "<upload_id>"
}
```

- 400 Bad Request (ejemplos):

```json
{ "error": "Archivo no enviado" }
```

- 500 Internal Server Error (ejemplo):

```json
{ "status": "error", "message": "detalle del error" }
```

Ejemplo con curl:

```bash
curl -X POST \
  -F "file=@/ruta/al/video.mp4" \
  http://localhost:5050/upload
```

Notas de implementación / riesgos:
- El envío de partes se hace de forma síncrona y bloqueante; para archivos grandes y entornos con alto tráfico conviene manejar uploads asíncronos o en background.
- No hay reintentos actualmente para `send_part` ni lógica de backoff.
- El tamaño de `CHUNK_SIZE` puede ajustarse según las recomendaciones de Notion y las limitaciones de red.

### POST /video

Descripción: añade un bloque `video` externo (tipo `external`) a la página de Notion configurada.

Request:
- Content-Type: application/json
- Body: `{ "video_url": "https://..." }`

Validaciones y comportamiento:
- Requiere `video_url` en el JSON del body.
- Valida que la URL comience con `https://` (si no, responde 400).
- Llama a `notion_client.attach_external_video(page_id, video_url)` que usa la API de Notion para añadir un bloque de tipo `video` con `external.url`.

Responses:
- 200 OK (éxito):

```json
{
  "status": "ok",
  "video_url": "https://..."
}
```

- 400 Bad Request (ejemplo):

```json
{ "error": "video_url es requerido" }
```

- 500 Internal Server Error (ejemplo):

```json
{ "status": "error", "message": "detalle del error" }
```

Ejemplo con curl:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"video_url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ"}' \
  http://localhost:5050/video
```

Detalles técnicos (archivos principales)

- `app.py`:
  - Define los endpoints Flask `/upload` y `/video`.
  - Orquestra el flujo: guardado temporal -> split -> create upload -> send parts -> complete -> attach.

- `file_utils.py`:
  - `save_to_temp_dir(file_storage)` guarda el archivo recibido por Flask en un directorio temporal y devuelve `(temp_dir, file_path)`.
  - `split_file(filepath, chunk_size)` lee el archivo en binario y devuelve una lista de tuplas `(part_number, bytes)`.

- `notion_client.py`:
  - `create_file_upload(filename, number_of_parts)` crea el recurso de upload multipart en la API de Notion.
  - `send_part(upload_url, part_number, data)` envía una parte al `upload_url` proporcionado por Notion.
  - `complete_upload(upload_id)` notifica a Notion que todas las partes fueron enviadas.
  - `attach_file_to_page(page_id, file_upload_id)` adjunta el archivo subido como un bloque `file` a la página.
  - `attach_external_video(page_id, video_url)` agrega un bloque `video` con `external.url`.

Variables de entorno relevantes
- NOTION_TOKEN: token de integración de Notion (requerido en producción)
- NOTION_PAGE_ID: id de la página de Notion donde se adjuntarán bloques

Mejoras sugeridas (próximos pasos)
- Añadir manejo de reintentos y backoff en `send_part`.
- Hacer el envío de partes asíncrono o en background (celery / asyncio) para no bloquear el worker.
- Añadir tests unitarios y de integración (mockear `requests` para `notion_client`).
- Validar tamaño máximo de archivo y tipos MIME aceptados.

Licencia y uso
- Este repositorio es un ejemplo; asegúrate de proteger `NOTION_TOKEN` y usar HTTPS en producción.

Contacto
- Para dudas o mejoras pide al autor que extienda esta documentación.
