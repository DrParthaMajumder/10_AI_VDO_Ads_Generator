from fastapi import APIRouter
from app.services.get_avatar_list import list_avatars

router = APIRouter()


@router.get("/avatars", summary="Get avatar list")
def get_avatar_list():
    return list_avatars()
