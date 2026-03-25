# file_utils.py
import os
import tempfile
import shutil

def save_to_temp_dir(file_storage):
    """
    Guarda un archivo Flask en un directorio temporal del sistema.
    Retorna: (temp_dir, file_path)
    """
    temp_dir = tempfile.TemporaryDirectory()
    file_path = os.path.join(temp_dir.name, file_storage.filename)
    # Support both Flask's FileStorage (has .save) and FastAPI's UploadFile
    if hasattr(file_storage, "save"):
        # Flask FileStorage
        file_storage.save(file_path)
    else:
        # FastAPI UploadFile
        # file_storage.file is a file-like object
        with open(file_path, "wb") as out:
            try:
                file_storage.file.seek(0)
            except Exception:
                pass
            shutil.copyfileobj(file_storage.file, out)
    return temp_dir, file_path


def split_file(filepath, chunk_size):
    """
    Divide un archivo en partes binarias.
    Retorna lista de tuplas: (part_number, bytes)
    """
    parts = []
    with open(filepath, "rb") as f:
        part_number = 1
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            parts.append((part_number, chunk))
            part_number += 1
    return parts
