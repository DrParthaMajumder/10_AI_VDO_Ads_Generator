import logging
from typing import Dict, Any
from uuid import UUID
from app.utils.supabase_client import supabase
from app.data.tables import VIDEO_DATA_TABLE

from app.exceptions import NotFoundError, ExternalServiceError

logger = logging.getLogger(__name__)


def get_video_script_by_id(id: UUID) -> Dict[str, Any]:
    try:
        response = supabase.table(VIDEO_DATA_TABLE).select("*").eq("id", str(id)).execute()
        if response.data and len(response.data) > 0:
            return response.data[0]

        raise NotFoundError("Video script not found", details={"id": str(id)})
    except NotFoundError:
        raise
    except Exception as e:
        logger.exception("get_video_script_by_id failed")
        raise ExternalServiceError(
            "Failed to fetch video script",
            details={"table": VIDEO_DATA_TABLE, "operation": "select", "id": str(id), "error": repr(e)},
        ) from e
