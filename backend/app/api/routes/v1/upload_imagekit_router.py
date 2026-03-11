import logging
import os
from pathlib import Path
import shutil
import tempfile

from fastapi import APIRouter, File, UploadFile
from app.services.upload_imagekit import upload_image_to_imagekit

router = APIRouter()

logger = logging.getLogger(__name__)


@router.post("/upload-imagekit", summary="Upload image to ImageKit and get URL")
def upload_image(file: UploadFile = File(...)):
    tmp_path = None
    try:
        # Save uploaded file to a temporary file
        suffix = Path(file.filename or "").suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name
        # Upload to ImageKit
        url = upload_image_to_imagekit(tmp_path, file_name=file.filename)
        return {"url": url}
    except Exception:
        logger.exception("/upload-imagekit failed")
        raise
    finally:
        if tmp_path:
            try:
                os.remove(tmp_path)
            except Exception:
                pass
