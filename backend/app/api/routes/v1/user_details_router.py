from fastapi import APIRouter
from app.services.user_details import (
    User,
    create_user_in_db,
    get_all_users,
    get_user_by_email,
    deduct_credits,
    add_credits,
)

router = APIRouter()


@router.post("/users/", response_model=dict)
async def create_user(user: User):
    return create_user_in_db(user)


@router.get("/users/", response_model=list[dict])
async def get_users():
    return get_all_users()


@router.get("/users/email/{email}", response_model=dict)
async def get_user_by_email_route(email: str):
    return get_user_by_email(email)


@router.post("/users/{user_id}/deduct-credits")
async def deduct_credits_route(user_id: str, amount: int):
    return deduct_credits(user_id, amount)


@router.post("/users/{user_id}/add-credits")
async def add_credits_route(user_id: str, amount: int):
    return add_credits(user_id, amount)
