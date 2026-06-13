from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://cyberuser:cyberpass@postgres:5432/cyberrange"
    REDIS_URL: str = "redis://redis:6379/0"
    SECRET_KEY: str = "changeme-in-production-use-32-char-secret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    class Config:
        env_file = ".env"

settings = Settings()