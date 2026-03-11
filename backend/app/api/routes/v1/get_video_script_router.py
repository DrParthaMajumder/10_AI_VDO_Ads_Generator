from fastapi import APIRouter
from pydantic import BaseModel
from uuid import UUID
from app.services.get_video_script import get_video_script_by_id

router = APIRouter()


@router.get("/get-video-script")
def get_video_script(id: UUID):
    return get_video_script_by_id(id)
