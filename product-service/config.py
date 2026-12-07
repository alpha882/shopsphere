import os
class Settings:
    PORT = int(os.getenv("PORT", "8002"))
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./products.db")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-change-this-secret")
settings = Settings()
