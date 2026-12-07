import os
class Settings:
    PORT = int(os.getenv("PORT", "8001"))
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-change-this-secret")
settings = Settings()
