
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./backend/oneclick.db"
    frontend_origin: str = "http://localhost:3000"

    # Kept for optional hostname restrictions.
    # Leave empty to allow public websites generally.
    allowed_replay_hosts: str = ""

    model_config = SettingsConfigDict(
        env_file="backend/.env",
        extra="ignore"
    )

    @property
    def replay_hosts(self) -> set[str]:
        return {
            host.strip().lower()
            for host in self.allowed_replay_hosts.split(",")
            if host.strip()
        }


settings = Settings()
