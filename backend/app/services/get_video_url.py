import logging

import requests

from app.core.settings import get_settings
from app.exceptions import ConfigurationError, ExternalServiceError

logger = logging.getLogger(__name__)


def _get_headers() -> dict:
    s = get_settings()
    if not s.heygen_api_key:
        raise ConfigurationError("HEYGEN_API_KEY not found in environment")
    return {
        "accept": "application/json",
        "content-type": "application/json",
        "x-api-key": s.heygen_api_key,
    }


def get_video_url(video_id):
    url = f"https://api.heygen.com/v1/video_status.get?video_id={video_id}"
    headers = _get_headers()
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()["data"]
        status = data["status"]
        if status == "completed":
            return data["video_url"]
        return None
    except requests.RequestException as e:
        logger.exception("HeyGen get_video_url failed | video_id=%s", video_id)
        raise ExternalServiceError(
            "Failed to fetch video status",
            details={"provider": "heygen", "operation": "video.status", "video_id": video_id, "error": str(e)},
        ) from e
    except (KeyError, ValueError) as e:
        logger.exception("HeyGen get_video_url response parsing failed | video_id=%s", video_id)
        raise ExternalServiceError(
            "Invalid response from video provider",
            details={"provider": "heygen", "operation": "video.status", "video_id": video_id},
        ) from e


if __name__ == "__main__":
    # Replace with your actual video_id
    video_id = "23890fbe2ede44b8aa22f13ceb6f36b7"
    get_video_url(video_id)
