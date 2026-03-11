from fastapi import APIRouter
from pydantic import BaseModel, Field
from uuid import UUID
from typing import List, Dict, Any, Optional
from app.services.save_video_script import insert_video_script

router = APIRouter()


class ScriptItem(BaseModel):
    id: Optional[int]
    content: str


class SaveVideoScriptRequest(BaseModel):
    id: UUID
    user_id: UUID
    topic: Optional[str] = None
    script: Optional[List[ScriptItem]] = None
    image_urls: Optional[List[str]] = None
    voice_id: Optional[str] = None
    avatar_id: Optional[str] = None


@router.post("/save-video-script")
def save_video_script(data: SaveVideoScriptRequest):
    script_data = [item.dict() for item in data.script] if data.script else None
    video_id = insert_video_script(
        id=data.id,
        user_id=data.user_id,
        topic=data.topic,
        script=script_data,
        image_urls=data.image_urls,
        voice_id=data.voice_id,
        avatar_id=data.avatar_id,
    )
    return {"id": str(video_id)}


"""
if data.script:
    script_data = []
    for item in data.script:
        script_data.append(item.dict())
else:
    script_data = None

"""
        
