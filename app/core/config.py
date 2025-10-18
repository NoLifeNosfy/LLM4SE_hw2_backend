from pydantic_settings import BaseSettings, SettingsConfigDict
import os

# Define the path to the .env file
# This assumes your .env file is in the `backend` directory, one level above the `app` directory
env_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env')

class Settings(BaseSettings):
    """
    A class to hold all the application settings.
    It reads environment variables from a .env file.
    """
    # Supabase
    SUPABASE_URL: str
    SUPABASE_KEY: str

    # AI Provider API Keys (using optional for flexibility)
    OPENAI_API_KEY: str | None = None
    QWEN_API_KEY: str | None = None
    GLM_API_KEY: str | None = None

    # Other external services
    AMAP_KEY: str | None = None
    BAIDU_MAP_KEY: str | None = None
    IFLYTEK_API_KEY: str | None = None

    # Model configuration for pydantic-settings
    model_config = SettingsConfigDict(
        env_file=env_file_path,
        env_file_encoding='utf-8',
        extra='ignore'  # Ignore extra fields from the .env file
    )

# Create a single instance of the settings to be used throughout the application
settings = Settings()
