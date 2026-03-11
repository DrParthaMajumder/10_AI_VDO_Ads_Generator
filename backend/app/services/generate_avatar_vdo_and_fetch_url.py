import logging
import time
import requests

from app.core.settings import get_settings
from app.exceptions import ConfigurationError, ExternalServiceError, AppError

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

def create_avatar_video(script, avatar_id, voice_id, background_image_url):
    url = "https://api.heygen.com/v2/video/generate"
    headers = _get_headers()
    payload = {
        "video_inputs": [
            {
                "character": {
                    "type": "avatar",
                    "avatar_id": avatar_id,
                    "talking_style": "stable",
                    "expression": "default",
                    "avatar_style": "normal",
                    "scale": 1.0,
                    "offset": {"x": 0, "y": 0},
                },
                "voice": {
                    "type": "text",
                    "voice_id": voice_id,
                    "input_text": script,
                    "emotion": "Excited",
                    "speed": 1.0,
                    "pitch": 1.0,
                },
                "background": {
                    "type": "image",
                    "url": background_image_url
                },
            }
        ],
        "caption": False,
        "dimension": {"width": 1280, "height": 720},
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        video_id = response.json()["data"]["video_id"]
        logger.info("HeyGen video request created | video_id=%s", video_id)
        return video_id
    except requests.RequestException as e:
        logger.exception("HeyGen create video request failed")
        raise ExternalServiceError(
            "Failed to create avatar video",
            details={"provider": "heygen", "operation": "video.generate", "error": str(e)},
        ) from e
    except (KeyError, ValueError) as e:
        logger.exception("HeyGen create video response parsing failed")
        raise ExternalServiceError(
            "Invalid response from video provider",
            details={"provider": "heygen", "operation": "video.generate"},
        ) from e

def poll_video_url(video_id, max_retries=100, wait_seconds=10):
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
                logger.info("HeyGen video completed | video_id=%s", video_id)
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
    # Set your parameters here
    script = "Hey there! I’m your friendly AI cartoon buddy! ..."
    avatar_id = "Abigail_expressive_2024112501"
    voice_id = "73c0b6a2e29d4d38aca41454bf58c955"
    background_image_url = "https://ik.imagekit.io/4cuhyfgef/image_BmhxdMorF.png"

    # Step 1: Create video
    video_id = create_avatar_video(script, avatar_id, voice_id, background_image_url)
    # Step 2: Poll until video is ready
    final_url = poll_video_url(video_id)
    if final_url:
        logger.info("Final video URL | url=%s", final_url)