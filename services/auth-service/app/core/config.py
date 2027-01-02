from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "ShopSphere Auth Service"
    APP_ENV: str
    DEBUG: bool

    HOST: str = "127.0.0.1"
    PORT: int = 8003

    MONGODB_URL: str
    DATABASE_NAME: str

    JWT_PRIVATE_KEY_PATH: str
    JWT_PUBLIC_KEY_PATH: str
    JWT_ALGORITHM: str

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    JWT_ISSUER: str
    JWT_AUDIENCE: str

    USER_SERVICE_URL: str

    HTTP_TIMEOUT: float = 10.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
