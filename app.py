# app.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
import logging
from pydantic import BaseModel, HttpUrl

from config import CHUNK_SIZE, FLASK_HOST, FLASK_PORT
from file_utils import save_to_temp_dir, split_file
from notion_client import (
    create_file_upload,
    send_part,
    complete_upload,
    attach_file_to_page,
    attach_external_video,
)

app = FastAPI(title="Notion API - FastAPI")

# Configure basic logging for progress reporting
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


class VideoRequest(BaseModel):
    video_url: HttpUrl
    page_id: str


@app.post("/upload")
def upload_video(file: UploadFile = File(...), page_id: str = Form(...)):
    """Sube un archivo a Notion y lo adjunta a la página `page_id` proporcionada."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nombre de archivo vacío")

    temp_dir = None
    try:
        # 1. Guardar en directorio temporal del sistema (compatible con UploadFile)
        temp_dir, file_path = save_to_temp_dir(file)

        # 2. Split en memoria controlada
        parts = split_file(file_path, CHUNK_SIZE)

        # 3. Crear upload multipart
        upload = create_file_upload(file.filename, len(parts))
        upload_id = upload["id"]
        upload_url = upload.get("upload_url")

        # 4. Enviar partes y registrar progreso por bytes
        total_bytes = sum(len(data) for _, data in parts)
        bytes_sent = 0

        for part_number, data in parts:
            send_part(upload_url, part_number, data)
            bytes_sent += len(data)
            percent = (bytes_sent / total_bytes) * 100 if total_bytes else 100
            logger.info(f"Upload progress: {percent:.2f}% ({bytes_sent}/{total_bytes} bytes) - part {part_number}")

        # 5. Completar upload
        complete_upload(upload_id)

        # 6. Adjuntar a página (usando page_id pasado por el client)
        attach_file_to_page(page_id, upload_id)

        return JSONResponse({"status": "ok", "file_upload_id": upload_id})

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_dir:
            temp_dir.cleanup()


@app.post("/video")
def add_video_block(req: VideoRequest):
    """Agrega un bloque de video externo a la página `page_id` proporcionada."""
    video_url = str(req.video_url)
    page_id = req.page_id

    if not video_url.startswith("https://"):
        raise HTTPException(status_code=400, detail="La URL debe ser HTTPS")

    try:
        attach_external_video(page_id, video_url)
        return JSONResponse({"status": "ok", "video_url": video_url})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=FLASK_HOST, port=FLASK_PORT)
