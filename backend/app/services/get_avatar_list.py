import requests
import logging
from typing import Dict, List

from app.core.settings import get_settings
from app.exceptions import ConfigurationError, ExternalServiceError

logger = logging.getLogger(__name__)


def _get_headers() -> dict:
    s = get_settings()
    if not s.heygen_api_key:
        raise ConfigurationError("HEYGEN_API_KEY not found in environment")
    return {
        "accept": "application/json",
        "x-api-key": s.heygen_api_key,
    }

def list_avatars() -> List[Dict[str, str]]:
    url = "https://api.heygen.com/v2/avatars"
    headers = _get_headers()

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        avatars = response.json()["data"].get("avatars", [])
    except requests.RequestException as e:
        logger.exception("HeyGen list avatars failed")
        raise ExternalServiceError(
            "Failed to fetch avatars",
            details={"provider": "heygen", "operation": "avatars.list", "error": str(e)},
        ) from e
    except (KeyError, ValueError) as e:
        logger.exception("HeyGen list avatars response parsing failed")
        raise ExternalServiceError(
            "Invalid response from video provider",
            details={"provider": "heygen", "operation": "avatars.list"},
        ) from e

    # Only return important fields
    return [
        {
            "id": avatar["avatar_id"],
            "name": avatar["avatar_name"],
            "preview": avatar.get("preview_image_url", ""),
        }
        for avatar in avatars
    ]

if __name__ == "__main__":
    avatars = list_avatars()
    logger.info("avatars=%s", avatars)
