import logging
import time

import requests

from app.core.settings import get_settings
from app.exceptions import AppError, ConfigurationError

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

def get_heygen_video_url(video_id, max_retries=10, wait_seconds=10):
    headers = _get_headers()
    status_url = f"https://api.heygen.com/v1/video_status.get?video_id={video_id}"

    for attempt in range(max_retries):
        logger.info("Polling HeyGen video status | attempt=%s video_id=%s", attempt + 1, video_id)
        try:
            response = requests.get(status_url, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json().get("data", {})
            status = data.get("status")
            video_url = data.get("video_url")
            logger.info("HeyGen video status | video_id=%s status=%s", video_id, status)
            if status == "completed" and video_url:
                return video_url
        except requests.RequestException as e:
            logger.warning("HeyGen status poll failed | video_id=%s error=%s", video_id, str(e))
        except ValueError as e:
            logger.warning("HeyGen status poll JSON parse failed | video_id=%s error=%s", video_id, str(e))

        time.sleep(wait_seconds)

    raise AppError(
        status_code=504,
        code="video_generation_timeout",
        message="Video generation timed out",
        details={"video_id": video_id, "max_retries": max_retries},
    )

if __name__ == "__main__":
    test_video_id = "09a2d49bd3e049a89bda976ee2bfa906"
    final_url = get_heygen_video_url(test_video_id)
    if final_url:
        logger.info("Final video URL | url=%s", final_url)
