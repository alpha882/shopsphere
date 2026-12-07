import os
class Settings:
    PORT = int(os.getenv("PORT", "8004"))
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./payments.db")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-change-this-secret")
    USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8001")
settings = Settings()
