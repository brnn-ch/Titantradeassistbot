"""Application configuration, loaded from environment / .env file.

Uses pydantic-settings so every value can be overridden by an environment
variable (case-insensitive). On Cloud Run, set these as service env vars or
via Secret Manager instead of shipping a .env file.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Core ---
    secret_key: str = "dev-secret-change-me"
    env: str = "development"  # development | test | production

    # --- JWT ---
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24          # 1 day
    remember_me_expire_minutes: int = 60 * 24 * 30      # 30 days
    reset_token_expire_minutes: int = 60                # 1 hour

    # --- Firestore ---
    gcp_project_id: str | None = None
    google_application_credentials: str | None = None

    # --- Google OAuth ---
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str | None = None

    # --- Mail (Resend) ---
    resend_api_key: str | None = None
    mail_from: str = "TitanTrade <onboarding@resend.dev>"

    # --- Telegram ---
    telegram_bot_token: str | None = None
    telegram_bot_username: str | None = None
    telegram_webhook_secret: str | None = None
    # Destek sistemi: adminin (senin) kişisel Telegram chat ID'in. Yalnızca bu
    # ID'den gelen mesajlar admin komutu (/yanit, /kapat, /bilet, /biletler)
    # olarak kabul edilir; diğer herkes için bu komutlar yok sayılır.
    admin_telegram_chat_id: str | None = None

    # --- Titan AI (Claude API; eğitici asistan) ---
    # ANTHROPIC_API_KEY yalnızca backend'de kullanılır; frontend'e ASLA gitmez.
    anthropic_api_key: str | None = None
    # Eğitici chatbot için Haiku 4.5 (hızlı + ucuz, talimat takibi güçlü). TITAN_AI_MODEL
    # ile claude-sonnet-4-6 veya claude-opus-4-8'e yükseltilebilir.
    titan_ai_model: str = "claude-haiku-4-5-20251001"

    # --- Frontend ---
    frontend_url: str = "http://localhost:8000"

    # ---- Derived helpers ----
    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"

    @property
    def is_test(self) -> bool:
        return self.env.lower() == "test"

    @property
    def google_oauth_configured(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)

    @property
    def mail_configured(self) -> bool:
        return bool(self.resend_api_key)

    @property
    def telegram_configured(self) -> bool:
        return bool(self.telegram_bot_token)

    @property
    def admin_configured(self) -> bool:
        return bool(self.admin_telegram_chat_id)

    @property
    def titan_ai_configured(self) -> bool:
        return bool(self.anthropic_api_key)

    @property
    def use_firestore(self) -> bool:
        """Use Firestore when a project id is configured and we are not testing.

        Cloud Run always sets GCP_PROJECT_ID, so production uses Firestore.
        Locally, leaving it empty falls back to the in-memory store.
        """
        if self.is_test:
            return False
        return bool(self.gcp_project_id)


@lru_cache
def get_settings() -> Settings:
    return Settings()
