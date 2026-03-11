import os
import requests

import logging

from app.core.settings import get_settings
from app.exceptions import BadRequestError, ConfigurationError, ExternalServiceError

logger = logging.getLogger(__name__)


def upload_image_to_imagekit(image_path, file_name=None, folder=None):
    if not os.path.isfile(image_path):
        raise BadRequestError("File not found", details={"path": image_path})
    if file_name is None:
        file_name = os.path.basename(image_path)

    with open(image_path, "rb") as f:
        s = get_settings()
        if not s.imagekit_private_key:
            raise ConfigurationError("IMAGEKIT_PRIVATE_KEY is missing")

        files = {"file": (file_name, f)}
        data = {"fileName": file_name}
        if folder:
            data["folder"] = folder

        try:
            resp = requests.post(
                "https://upload.imagekit.io/api/v1/files/upload",
                auth=(s.imagekit_private_key, ""),
                files=files,
                data=data,
                timeout=60,
            )
        except requests.RequestException as e:
            logger.exception("ImageKit upload request failed")
            raise ExternalServiceError(
                "Image upload failed",
                details={"provider": "imagekit", "operation": "files.upload", "error": str(e)},
            ) from e

        if resp.status_code >= 400:
            logger.error("ImageKit upload failed | status=%s body=%s", resp.status_code, resp.text)
            raise ExternalServiceError(
                "Image upload failed",
                details={"provider": "imagekit", "operation": "files.upload", "status": resp.status_code},
            )

        try:
            payload = resp.json()
        except ValueError as e:
            logger.exception("ImageKit upload returned non-JSON")
            raise ExternalServiceError(
                "Image upload failed",
                details={"provider": "imagekit", "operation": "files.upload"},
            ) from e

        url = payload.get("url")
        if not url:
            logger.error("ImageKit upload missing url | payload=%s", payload)
            raise ExternalServiceError(
                "Image upload failed",
                details={"provider": "imagekit", "operation": "files.upload"},
            )
        return url
