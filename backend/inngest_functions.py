# app/inngest_functions.py
import re
import os
import asyncio
import inngest
import logging
from uuid import UUID
from uuid import uuid4
from app.services.generate_avatar_vdo_and_fetch_url import create_avatar_video, poll_video_url
from app.utils.supabase_client import supabase
from app.data.tables import VIDEO_DATA_TABLE, VIDEOS_TABLE
from app.exceptions import ConfigurationError, ExternalServiceError, ValidationError

logger = logging.getLogger(__name__)


def _is_inngest_dev() -> bool:
    return (os.getenv("INNGEST_DEV") or "").strip().lower() in {"1", "true", "yes", "y", "on"}


def _validate_signing_key(signing_key: str) -> None:
    if not signing_key.startswith("signkey-"):
        raise ConfigurationError(
            "Invalid INNGEST_SIGNING_KEY format",
            details={"hint": "Expected something like 'signkey-test-<hex>' or 'signkey-prod-<hex>'."},
        )

    parts = signing_key.split("-", 2)
    if len(parts) < 3:
        raise ConfigurationError(
            "Invalid INNGEST_SIGNING_KEY format",
            details={"hint": "Expected something like 'signkey-test-<hex>' or 'signkey-prod-<hex>'."},
        )

    hex_part = parts[2]
    if not re.fullmatch(r"[0-9a-fA-F]+", hex_part):
        raise ConfigurationError(
            "Invalid INNGEST_SIGNING_KEY format",
            details={"hint": "The last part of the signing key must be hex."},
        )


def _get_inngest_signing_key() -> str | None:
    signing_key = (os.getenv("INNGEST_SIGNING_KEY") or "").strip()
    if not signing_key:
        if _is_inngest_dev():
            return None
        raise ConfigurationError(
            "Missing INNGEST_SIGNING_KEY env var",
            details={
                "hint": "For production you must set INNGEST_SIGNING_KEY. For local dev you can omit it if INNGEST_DEV=1, or set it from the Dev Server UI.",
            },
        )

    _validate_signing_key(signing_key)
    return signing_key

inngest_client = inngest.Inngest(
    app_id="heygen_step_app",
    signing_key=_get_inngest_signing_key(),
    logger=logger,
)

@inngest_client.create_function(
    fn_id="generate_avatar_video_step_inngest",
    trigger=inngest.TriggerEvent(event="heygen/video.generate-inngest"),
)
async def generate_avatar_video_step_inngest(ctx: inngest.Context):
    try:
        logger.info("Inngest event received | event=%s", ctx.event)
        data = getattr(ctx.event, "data", None) or {}

        videodata_id_raw = data.get("videodata_id")
        videodata_id = str(videodata_id_raw or "").strip()

        script = str(data.get("script") or "").strip()
        avatar_id = str(data.get("avatar_id") or "").strip()
        voice_id = str(data.get("voice_id") or "").strip()
        background_image_url = str(data.get("background_image_url") or "").strip()

        if not videodata_id:
            raise ValidationError("Missing 'videodata_id'", details={"field": "videodata_id"})
        try:
            UUID(videodata_id)
        except Exception as e:
            raise ValidationError(
                "Invalid 'videodata_id' UUID",
                details={"field": "videodata_id", "value": videodata_id},
            ) from e

        if not script:
            raise ValidationError("Missing 'script'", details={"field": "script"})
        if not avatar_id:
            raise ValidationError("Missing 'avatar_id'", details={"field": "avatar_id"})
        if not voice_id:
            raise ValidationError("Missing 'voice_id'", details={"field": "voice_id"})
        if not background_image_url:
            raise ValidationError("Missing 'background_image_url'", details={"field": "background_image_url"})

        # Step 1: Generate video
        async def _create_video() -> str:
            return await asyncio.to_thread(
                create_avatar_video,
                script=script,
                avatar_id=avatar_id,
                voice_id=voice_id,
                background_image_url=background_image_url,
            )

        video_id = await ctx.step.run(
            "create-avatar-video",
            _create_video,
        )

        # Step 2: Poll for completion
        async def _poll_video_url() -> str:
            return await asyncio.to_thread(poll_video_url, video_id)

        final_url = await ctx.step.run(
            "poll-video-url",
            _poll_video_url,
        )
        status = "completed" if final_url else "failed"

        # Step 3: Store result in Supabase (child table: videos)
        def store_in_supabase():
            parent = (
                supabase.table(VIDEO_DATA_TABLE)
                .select("user_id")
                .eq("id", videodata_id)
                .limit(1)
                .execute()
            )
            parent_rows = getattr(parent, "data", None) or []
            if not parent_rows:
                raise ValidationError(
                    "video_data row not found",
                    details={"video_data_id": videodata_id},
                )

            user_id = parent_rows[0].get("user_id")
            if not user_id:
                raise ValidationError(
                    "video_data.user_id missing",
                    details={"video_data_id": videodata_id},
                )

            payload = {
                "id": str(uuid4()),
                "video_data_id": videodata_id,
                "user_id": user_id,
                "heygen_video_id": video_id,
                "status": status,
                "video_url": final_url,
                "error": None,
            }

            supabase.table(VIDEOS_TABLE).insert(payload).execute()
            return None

        await ctx.step.run("store-in-supabase", store_in_supabase)

        return {
            "video_id": video_id,
            "final_video_url": final_url,
        }
    except Exception as e:
        logger.exception("Error in Inngest function generate_avatar_video_step_inngest")
        raise ExternalServiceError(
            "Inngest function execution failed",
            details={"error": str(e), "event": str(ctx.event)},
        ) from e
