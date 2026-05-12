from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    MAX_VIDEO_SIZE_MB: int = 15
    CORS_ORIGINS: str = "*"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_DAYS: int = 90
    VIDEO_STORAGE_PATH: str = "/app/data/videos"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"


settings = Settings()
