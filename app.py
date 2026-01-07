# app.py
from flask import Flask, request, jsonify
from notion_client import attach_external_video

from config import (
    NOTION_PAGE_ID,
    CHUNK_SIZE,
    FLASK_DEBUG,
    FLASK_HOST,
    FLASK_PORT
)
from file_utils import save_to_temp_dir, split_file
from notion_client import (
    create_file_upload,
    send_part,
    complete_upload,
    attach_file_to_page
)

app = Flask(__name__)

@app.route("/upload", methods=["POST"])
def upload_video():
    if "file" not in request.files:
        return jsonify({"error": "Archivo no enviado"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Nombre de archivo vacío"}), 400

    try:
        # 1. Guardar en directorio temporal del sistema
        temp_dir, file_path = save_to_temp_dir(file)

        # 2. Split en memoria controlada
        parts = split_file(file_path, CHUNK_SIZE)

        # 3. Crear upload multipart
        upload = create_file_upload(file.filename, len(parts))
        upload_id = upload["id"]
        upload_url = upload["upload_url"]

        # 4. Enviar partes
        for part_number, data in parts:
            send_part(upload_url, part_number, data)

        # 5. Completar upload
        complete_upload(upload_id)

        # 6. Adjuntar a página
        attach_file_to_page(NOTION_PAGE_ID, upload_id)

        return jsonify({
            "status": "ok",
            "file_upload_id": upload_id
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

    finally:
        # 7. Limpieza automática del directorio temporal
        temp_dir.cleanup()

@app.route("/video", methods=["POST"])
def add_video_block():
    data = request.get_json(silent=True)

    if not data or "video_url" not in data:
        return jsonify({
            "error": "video_url es requerido"
        }), 400

    video_url = data["video_url"]

    if not video_url.startswith("https://"):
        return jsonify({
            "error": "La URL debe ser HTTPS"
        }), 400

    try:
        attach_external_video(NOTION_PAGE_ID, video_url)

        return jsonify({
            "status": "ok",
            "video_url": video_url
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == "__main__":
    app.run(
        debug=FLASK_DEBUG,
        host=FLASK_HOST,
        port=FLASK_PORT
    )
