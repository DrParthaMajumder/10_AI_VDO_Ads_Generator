# app/generate_avatar_vdo_and_fetch_url_router.py
from fastapi import APIRouter
from pydantic import BaseModel
import inngest
import logging
from uuid import UUID

from app.exceptions import ExternalServiceError, NotFoundError
from app.data.tables import VIDEO_DATA_TABLE, VIDEOS_TABLE

router = APIRouter()

logger = logging.getLogger(__name__)

class AvatarVideoRequest(BaseModel):
    videodata_id: UUID
    script: str
    avatar_id: str
    voice_id: str
    background_image_url: str

from inngest_functions import inngest_client

@router.post("/generate-avatar-video-inngest")
async def generate_avatar_video_endpoint(request: AvatarVideoRequest):
    event = inngest.Event(
        name="heygen/video.generate-inngest",
        data=request.model_dump(mode="json"),
    )
    try:
        result = await inngest_client.send(event)
        logger.info("Inngest event sent | event=%s", event.name)
        return result
    except Exception as e:
        logger.exception("Failed to send Inngest event | event=%s", event.name)
        raise ExternalServiceError(
            "Failed to send event to Inngest",
            details={"event": event.name, "error": str(e)},
        ) from e

@router.get("/get-video-status")
async def get_video_status(id: str):
    from app.utils.supabase_client import supabase
    data = (
        supabase.table(VIDEOS_TABLE)
        .select("status", "video_url")
        .eq("video_data_id", id)
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )
    rows = getattr(data, "data", None) or []
    if not rows:
        raise NotFoundError("Video status not found", details={"video_data_id": id, "table": VIDEOS_TABLE})

    row = rows[0] or {}
    status = row.get("status")
    video_url = row.get("video_url")

    if status not in ["completed", "failed"]:
        return {"status": "processing", "final_video_url": None}

    return {"status": status, "final_video_url": video_url}

