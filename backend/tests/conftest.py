import sys
from pathlib import Path


# Ensure `backend/` is on sys.path so tests can import `app.*`.
_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))
