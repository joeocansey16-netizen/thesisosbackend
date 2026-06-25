import os
from functools import lru_cache


class Settings:
    # Claude API
    anthropic_api_key: str = os.environ.get("ANTHROPIC_API_KEY", "")
    claude_model: str = "claude-sonnet-4-6"

    # Supabase
    supabase_url: str = os.environ.get("SUPABASE_URL", "")
    supabase_key: str = os.environ.get("SUPABASE_SERVICE_KEY", "")

    # OpenAlex (no key needed, but good practice to set a contact email
    # per OpenAlex's "polite pool" guidance for faster, more reliable responses)
    openalex_contact_email: str = os.environ.get("OPENALEX_CONTACT_EMAIL", "")


@lru_cache
def get_settings() -> Settings:
    return Settings()
