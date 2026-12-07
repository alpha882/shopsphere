import os
class Settings:
    PORT = int(os.getenv("PORT", "8003"))
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./orders.db")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-change-this-secret")
    USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8001")
    PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://product-service:8002")
    PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment-service:8004")
settings = Settings()
