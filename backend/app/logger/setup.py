"""Application-wide logging setup.

Centralizes logging configuration for the backend and aligns third-party loggers
(notably Uvicorn) so all output goes through the same handlers and formatter.

Features:
- Console logging and optional rotating file logging.
- Text or JSON output (useful for structured logs).
- Uvicorn logger normalization (uvicorn, uvicorn.error, uvicorn.access) to avoid
  duplicate handlers and ensure consistent formatting.

Environment variables:
- LOG_LEVEL: Root log level (DEBUG|INFO|WARNING|ERROR|CRITICAL). Default: INFO.
- LOG_TO_CONSOLE: Enable console logging (true/false). Default: true.
- LOG_CONSOLE_LEVEL: Console handler level. Default: WARNING.
- LOG_TO_FILE: Enable file logging (true/false). Default: true.
- LOG_FILE: File path for logs. If unset, a timestamped file is created.
- LOG_DIR: Directory for auto-created log files (when LOG_FILE is unset).
- LOG_FORMAT: text|json. Default: text.
- LOG_MAX_BYTES: Rotation size. Default: 1000000.
- LOG_BACKUP_COUNT: Rotated files to keep. Default: 3.
- LOG_CAPTURE_WARNINGS: Capture warnings module output (true/false). Default: false.
"""

import logging
import os
import sys
from datetime import datetime, timezone
import json
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

# Convert a string log level to its corresponding logging module integer value
def _parse_level(value: str, default: int = logging.INFO) -> int:
    v = (value or "").strip().upper()
    if not v:
        return default
    return getattr(logging, v, default)


# Convert a string representation of boolean to actual True/False
def _parse_bool(value: Optional[str], default: bool) -> bool:
    if value is None:
        return default
    v = value.strip().lower()
    if v in {"1", "true", "yes", "y", "on"}:
        return True
    if v in {"0", "false", "no", "n", "off"}:
        return False
    return default

# Custom JSON formatter for logging records
class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created).astimezone().isoformat(timespec="seconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        payload["process"] = record.process
        payload["thread"] = record.thread
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False)


def _build_levels(*, env_level: Optional[str], env_console_level: Optional[str], level: Optional[str]) -> tuple[int, int]:
    chosen_level = _parse_level(level or env_level or "", default=logging.INFO)
    chosen_console_level = _parse_level(env_console_level or "", default=logging.WARNING)
    return chosen_level, chosen_console_level


def _build_formatter(*, env_format: Optional[str]) -> logging.Formatter:
    chosen_format = (env_format or "").strip().lower() or "text"
    if chosen_format not in {"text", "json"}:
        chosen_format = "text"

    if chosen_format == "json":
        return _JsonFormatter()

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    fmt.converter = time.localtime
    return fmt


def _build_handlers(
    *,
    fmt: logging.Formatter,
    chosen_level: int,
    chosen_console_level: int,
    env_console: Optional[str],
    env_to_file: Optional[str],
    log_file: Optional[str],
    env_file: Optional[str],
    env_log_dir: Optional[str],
    max_bytes: Optional[int],
    backup_count: Optional[int],
    env_max: Optional[str],
    env_backup: Optional[str],
) -> tuple[list[logging.Handler], int, bool, object]:
    enable_console = _parse_bool(env_console, default=True)
    enable_file = _parse_bool(env_to_file, default=True)
    chosen_file = (log_file or env_file or "").strip() or None

    try:
        chosen_max = int(max_bytes if max_bytes is not None else (env_max or "1000000"))
    except Exception:
        chosen_max = 1_000_000

    try:
        chosen_backup = int(backup_count if backup_count is not None else (env_backup or "3"))
    except Exception:
        chosen_backup = 3

    handlers: list[logging.Handler] = []
    file_init_failed = False
    file_exc_info: object = None

    if enable_console:
        stream_handler = logging.StreamHandler(stream=sys.stdout)
        stream_handler.setLevel(chosen_console_level)
        stream_handler.setFormatter(fmt)
        handlers.append(stream_handler)

    if enable_file:
        try:
            if not chosen_file:
                logs_dir = Path((env_log_dir or "").strip()) if env_log_dir else (Path(__file__).resolve().parent / "logs")
                logs_dir.mkdir(parents=True, exist_ok=True)
                ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                chosen_file = str(logs_dir / f"{ts}_app.log")
            else:
                chosen_path = Path(chosen_file).expanduser()
                if chosen_path.parent:
                    chosen_path.parent.mkdir(parents=True, exist_ok=True)
                chosen_file = str(chosen_path)

            file_handler = RotatingFileHandler(
                chosen_file,
                maxBytes=chosen_max,
                backupCount=chosen_backup,
                encoding="utf-8",
                delay=True,
            )
            file_handler.setLevel(chosen_level)
            file_handler.setFormatter(fmt)
            handlers.append(file_handler)
        except Exception:
            file_init_failed = True
            file_exc_info = sys.exc_info()

    return handlers, chosen_level, file_init_failed, file_exc_info


def _configure_loggers(*, chosen_level: int, handlers: list[logging.Handler]) -> logging.Logger:
    root = logging.getLogger()
    root.setLevel(chosen_level)

    for h in list(root.handlers):
        root.removeHandler(h)

    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uv_logger = logging.getLogger(name)
        for h in list(uv_logger.handlers):
            uv_logger.removeHandler(h)
        uv_logger.propagate = True
        uv_logger.setLevel(chosen_level)

    for h in handlers:
        root.addHandler(h)

    return root


def setup_logging(
    *,
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    max_bytes: Optional[int] = None,
    backup_count: Optional[int] = None,
) -> None:
    env_level = os.getenv("LOG_LEVEL")
    env_file = os.getenv("LOG_FILE")
    env_console = os.getenv("LOG_TO_CONSOLE")
    env_console_level = os.getenv("LOG_CONSOLE_LEVEL")
    env_format = os.getenv("LOG_FORMAT")
    env_to_file = os.getenv("LOG_TO_FILE")
    env_log_dir = os.getenv("LOG_DIR")
    env_capture_warnings = os.getenv("LOG_CAPTURE_WARNINGS")
    env_max = os.getenv("LOG_MAX_BYTES")
    env_backup = os.getenv("LOG_BACKUP_COUNT")

    chosen_level, chosen_console_level = _build_levels(
        env_level=env_level,
        env_console_level=env_console_level,
        level=level,
    )
    fmt = _build_formatter(env_format=env_format)

    capture_warnings = _parse_bool(env_capture_warnings, default=False)

    if capture_warnings:
        logging.captureWarnings(True)

    handlers, chosen_level, file_init_failed, file_exc_info = _build_handlers(
        fmt=fmt,
        chosen_level=chosen_level,
        chosen_console_level=chosen_console_level,
        env_console=env_console,
        env_to_file=env_to_file,
        log_file=log_file,
        env_file=env_file,
        env_log_dir=env_log_dir,
        max_bytes=max_bytes,
        backup_count=backup_count,
        env_max=env_max,
        env_backup=env_backup,
    )

    root = _configure_loggers(chosen_level=chosen_level, handlers=handlers)

    if _parse_bool(env_to_file, default=True) and file_init_failed:
        if not root.handlers:
            logging.basicConfig(stream=sys.stderr, level=chosen_level)
        root.error("Failed to initialize file logging", exc_info=file_exc_info)
