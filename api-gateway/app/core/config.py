
from pydantic_settings import BaseSettings,SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME:str = "ShopSphere API Gateway"
    APP_ENV:str
    DEBUG:bool


    HOST:str
    PORT:int = 8000

    PRODUCT_SERVICE_URL:str
    ORDER_SERVICE_URL:str

    HTTP_TIMEOUT:float
    
    CORS_ORIGINS:list[str]

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Settings()