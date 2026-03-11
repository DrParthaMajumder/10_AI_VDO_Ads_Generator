import requests

import logging

from app.core.settings import get_settings
from app.exceptions import ConfigurationError, ExternalServiceError

logger = logging.getLogger(__name__)

def _get_headers() -> dict:
    s = get_settings()
    if not s.heygen_api_key:
        raise ConfigurationError("HEYGEN_API_KEY not found in environment")
    return {"Accept": "application/json", "X-Api-Key": s.heygen_api_key}


def list_voices():
    headers = _get_headers()
    try:
        resp = requests.get("https://api.heygen.com/v2/voices", headers=headers, timeout=30)
        resp.raise_for_status()
        voices = resp.json()["data"].get("voices", [])
    except requests.RequestException as e:
        logger.exception("HeyGen list voices failed")
        raise ExternalServiceError(
            "Failed to fetch voices",
            details={"provider": "heygen", "operation": "voices.list", "error": str(e)},
        ) from e
    except (KeyError, ValueError) as e:
        logger.exception("HeyGen list voices response parsing failed")
        raise ExternalServiceError(
            "Invalid response from video provider",
            details={"provider": "heygen", "operation": "voices.list"},
        ) from e
    # Only keep important fields
    return [
        {
            "voice_id": v["voice_id"],
            "name": v["name"],
            "language": v["language"],
            "gender": v["gender"],
            "preview_audio": v.get("preview_audio", ""),
        }
        for v in voices
    ]


if __name__ == "__main__":
    voices = list_voices()
    logger.info("voices=%s", voices)
