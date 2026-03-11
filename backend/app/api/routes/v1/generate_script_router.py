from fastapi import APIRouter
from pydantic import BaseModel
from app.services.generate_video_script import generate_video_scripts

from app.exceptions import ValidationError

router = APIRouter()


class ScriptRequest(BaseModel):
    topic: str


class ScriptOut(BaseModel):
    id: int
    content: str


class ScriptsResponse(BaseModel):
    scripts: list[ScriptOut]


@router.post("/generate-scripts", response_model=ScriptsResponse)
def generate_scripts(req: ScriptRequest):
    if not req.topic or not req.topic.strip():
        raise ValidationError("topic must be a non-empty string")
    scripts = generate_video_scripts(req.topic)
    return {"scripts": scripts}
