from datetime import datetime
from pydantic import BaseModel
import logging
from typing import Optional, List
from app.utils.supabase_client import supabase
from app.data.tables import USERS_TABLE

from app.exceptions import BadRequestError, NotFoundError, ExternalServiceError


logger = logging.getLogger(__name__)


class User(BaseModel):
    clerk_id: Optional[str] = None
    email: str
    credits: int = 5  # New users start with 5 free credits
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    image_url: Optional[str] = None


def _normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def create_user_in_db(user: User) -> dict:
    """Create a new user record in the `users` table.

    Checks whether a user with the same email already exists in Supabase.
    If not, inserts the provided user payload and returns the inserted row.

    Args:
        user: Pydantic `User` model containing the user data to insert.

    Returns:
        The inserted user row as a dict (first element of Supabase response data).

    Raises:
        HTTPException: 400 if a user with the same email already exists.
        HTTPException: 500 if the insert fails or an unexpected error occurs.
    """
    try:
        email = _normalize_email(user.email)
        payload = user.dict()
        payload["email"] = email

        existing = supabase.table(USERS_TABLE).select("*").eq("email", email).execute()
        if existing.data:
            return existing.data[0]

        response = supabase.table(USERS_TABLE).insert(payload).execute()
        if response.data:
            return response.data[0]

        err = getattr(response, "error", None)
        logger.error("Supabase insert returned no data (users) | error=%s response=%s", err, response)
        raise ExternalServiceError(
            "Failed to create user",
            details={"table": USERS_TABLE, "operation": "insert", "error": repr(err)},
        )
    except ExternalServiceError:
        raise
    except Exception as e:
        logger.exception("create_user_in_db failed")
        raise ExternalServiceError(
            "Failed to create user",
            details={"table": USERS_TABLE, "operation": "insert", "error": repr(e)},
        ) from e


def get_all_users() -> List[dict]:
    """Fetch all users from the `users` table.

    Retrieves all rows and converts `created_at` and `updated_at` ISO timestamps
    (when present) to `datetime` objects.

    Returns:
        A list of user rows as dicts.

    Raises:
        HTTPException: 500 if an unexpected error occurs while fetching users.
    """
    try:
        response = supabase.table(USERS_TABLE).select("*").execute()
        users = response.data or []

        for u in users:
            if u.get("created_at"):
                u["created_at"] = datetime.fromisoformat(u["created_at"].replace("Z", "+00:00"))
            if u.get("updated_at"):
                u["updated_at"] = datetime.fromisoformat(u["updated_at"].replace("Z", "+00:00"))

        return users
    except Exception as e:
        logger.exception("get_all_users failed")
        raise ExternalServiceError(
            "Failed to fetch users",
            details={"table": USERS_TABLE, "operation": "select", "error": repr(e)},
        ) from e


def get_user_by_email(email: str) -> dict:
    """Fetch a single user from the `users` table by email.

    Retrieves the first matching row and converts `created_at` and `updated_at`
    ISO timestamps (when present) to `datetime` objects.

    Args:
        email: Email address to search for.

    Returns:
        The matching user row as a dict.

    Raises:
        HTTPException: 404 if no user is found for the given email.
        HTTPException: 500 if an unexpected error occurs while fetching the user.
    """
    try:
        normalized = _normalize_email(email)
        response = supabase.table(USERS_TABLE).select("*").eq("email", normalized).execute()
        if response.data:
            u = response.data[0]
            if u.get("created_at"):
                u["created_at"] = datetime.fromisoformat(u["created_at"].replace("Z", "+00:00"))
            if u.get("updated_at"):
                u["updated_at"] = datetime.fromisoformat(u["updated_at"].replace("Z", "+00:00"))
            return u

        raise NotFoundError("User not found")
    except NotFoundError:
        raise
    except Exception as e:
        logger.exception("get_user_by_email failed")
        raise ExternalServiceError(
            "Failed to fetch user",
            details={"table": USERS_TABLE, "operation": "select", "email": _normalize_email(email), "error": repr(e)},
        ) from e


def deduct_credits(user_id: str, amount: int) -> dict:
    """Atomically deduct credits. Raises if insufficient."""
    try:
        response = supabase.rpc("deduct_user_credits", {"uid": user_id, "deduct": amount}).execute()
        if response.data is False:
            raise BadRequestError("Insufficient credits")
        return {"success": True}
    except BadRequestError:
        raise
    except Exception as e:
        logger.exception("deduct_credits failed")
        raise ExternalServiceError(
            "Failed to deduct credits",
            details={"operation": "rpc.deduct_user_credits", "user_id": user_id, "amount": amount, "error": repr(e)},
        ) from e


def add_credits(user_id: str, amount: int) -> dict:
    """Add credits (e.g., after payment)."""
    try:
        response = supabase.table(USERS_TABLE).update({"credits": f"credits + {amount}"}).eq("id", user_id).execute()
        if response.data:
            return response.data[0]

        err = getattr(response, "error", None)
        logger.error("Supabase add_credits returned no data | error=%s response=%s", err, response)
        raise ExternalServiceError(
            "Failed to add credits",
            details={"table": USERS_TABLE, "operation": "update", "user_id": user_id, "amount": amount, "error": repr(err)},
        )
    except ExternalServiceError:
        raise
    except Exception as e:
        logger.exception("add_credits failed")
        raise ExternalServiceError(
            "Failed to add credits",
            details={"table": USERS_TABLE, "operation": "update", "user_id": user_id, "amount": amount, "error": repr(e)},
        ) from e
