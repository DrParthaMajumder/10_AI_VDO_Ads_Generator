from fastapi import APIRouter
from app.services.get_voice_list import list_voices

router = APIRouter()


@router.get("/voices", summary="Get voice list", tags=["Voices"])
def get_voice_list():
    voices = list_voices()
    return {"voices": voices}
