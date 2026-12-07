import os
PORT = int(os.getenv("PORT", "8001"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
JWT_SECRET = os.getenv("JWT_SECRET", "replace-this-development-secret")
JWT_ALGORITHM = "HS256"
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@shop.local")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin123!")
