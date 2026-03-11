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


# ✅ Step 1: Create the video with avatar and dynamic background image
def create_avatar_video(script, avatar_id, voice_id, background_image_url):
    url = "https://api.heygen.com/v2/video/generate"
    headers = _get_headers()

    payload = {
        "video_inputs": [
            {
                "character": {
                    "type": "avatar",
                    "avatar_id": avatar_id,
                    "talking_style": "stable",        # stable | expressive
                    "expression": "default",          # happy, angry, sad, etc. (optional)
                    "avatar_style": "normal",         # normal | circle
                    "scale": 1.0,
                    "offset": {"x": 0, "y": 0},
                },
                "voice": {
                    "type": "text",
                    "voice_id": voice_id,
                    "input_text": script,
                    "emotion": "Excited",             # Excited, Sad, etc. (optional)
                    "speed": 1.0,
                    "pitch": 1.0,
                },
                "background": {
                    "type": "image",                  # ✅ Use an image background
                    "url": background_image_url        # ✅ Dynamic input value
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


# ✅ Step 2: Run it
if __name__ == "__main__":
    script = (
        "Hey there! I’m your friendly AI cartoon buddy! "
        "I may be virtual, but I’m packed with real personality. "
        "Whether you need help explaining tough topics, creating cool videos, "
        "or just want to bring a character to life — I'm here to make it fun and easy. "
        "Let’s turn your imagination into animation. Ready? Let’s go!"
    )

    avatar_id = "Abigail_expressive_2024112501"  # ✅ Replace with your valid avatar ID
    voice_id = "73c0b6a2e29d4d38aca41454bf58c955"  # ✅ Replace with your valid voice ID

    background_image_url = "https://ik.imagekit.io/4cuhyfgef/image_BmhxdMorF.png"  # ✅ Input: replace as needed

    video_id = create_avatar_video(script, avatar_id, voice_id, background_image_url)
    logger.info("Video creation requested | video_id=%s", video_id)
