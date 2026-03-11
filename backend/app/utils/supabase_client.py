from supabase import create_client, Client

from app.core.settings import get_settings
from app.exceptions import ConfigurationError

s = get_settings()
if not s.supabase_service_role_key:
    raise ConfigurationError(
        "Missing required env var: SUPABASE_SERVICE_ROLE_KEY",
        details={"env_var": "SUPABASE_SERVICE_ROLE_KEY"},
    )

supabase: Client = create_client(s.supabase_url, s.supabase_service_role_key)
