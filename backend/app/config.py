from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    nvidia_api_key: str = ""
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_model: str = "meta/llama-3.1-70b-instruct"
    crawl_interval: int = 60
    chroma_path: str = "./chromadb"
    cors_origins: str = "http://localhost:3000"
    official_site: str = "https://www.hes.edu.in/"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
