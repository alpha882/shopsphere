import os
PORT=int(os.getenv("PORT","8002")); DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./products.db")
JWT_SECRET=os.getenv("JWT_SECRET","replace-this-development-secret")

INTERNAL_SERVICE_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN","local-internal-token")
