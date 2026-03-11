from fastapi import APIRouter
from pydantic import BaseModel
from app.services.generate_avatar_vdo_and_fetch_url import create_avatar_video, poll_video_url

router = APIRouter()

class AvatarVideoRequest(BaseModel):
    script: str
    avatar_id: str
    voice_id: str
    background_image_url: str

class AvatarVideoResponse(BaseModel):
    video_id: str
    final_video_url: str | None

@router.post("/generate-avatar-video", response_model=AvatarVideoResponse)
def generate_avatar_video_endpoint(request: AvatarVideoRequest):
    video_id = create_avatar_video(
        script=request.script,
        avatar_id=request.avatar_id,
        voice_id=request.voice_id,
        background_image_url=request.background_image_url,
    )
    final_url = poll_video_url(video_id)
    return {"video_id": video_id, "final_video_url": final_url}
