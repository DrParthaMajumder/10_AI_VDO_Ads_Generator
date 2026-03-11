import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from uuid import uuid4
from app.utils.supabase_client import supabase
from app.data.tables import VIDEO_DATA_TABLE

from app.exceptions import ExternalServiceError


logger = logging.getLogger(__name__)


def insert_video_script(
    id: UUID,
    user_id: UUID,
    topic: Optional[str] = None,
    script: Optional[List[Dict[str, Any]]] = None,
    image_urls: Optional[List[str]] = None,
    voice_id: Optional[str] = None,
    avatar_id: Optional[str] = None,
) -> UUID:
    payload = {
        "id": str(id),
        "user_id": str(user_id),
        "topic": topic,
        "script": script,
        "image_urls": image_urls,
        "voice_id": voice_id,
        "avatar_id": avatar_id,
    }

    # NOTE: print() is often buffered/hidden depending on how the server is started.
    # Use logging so it reliably shows up in backend console.
    logger.info("video_data insert payload=%s", payload)

    try:
        response = supabase.table(VIDEO_DATA_TABLE).insert(payload).execute()
    except Exception as e:
        logger.exception("Supabase insert exception (video_data)")
        raise ExternalServiceError(
            "Failed to save video script",
            details={"table": VIDEO_DATA_TABLE, "operation": "insert", "error": repr(e)},
        ) from e

    if response.data:
        return response.data[0]["id"]

    err = getattr(response, "error", None)
    logger.error("Supabase insert returned no data. error=%s response=%s", err, response)
    raise ExternalServiceError(
        "Failed to save video script",
        details={"table": VIDEO_DATA_TABLE, "operation": "insert", "error": repr(err)},
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    user_id = UUID("1d80fd9c-dfd8-4ea1-a2e3-05a9722a1704")

    inserted_id = insert_video_script(
        id=uuid4(),
        user_id=user_id,
        topic="Test topic",
        script=[{"id": 1, "content": "Test script content"}],
        image_urls=["https://images.unsplash.com/photo-1557804506-669a67965ba0?w=1920&h=1080"],
        voice_id="f38a635bee7a4d1f9b0a654a31d050d2",
        avatar_id="Abigail_expressive_2024112501",
    )

    print(inserted_id)
