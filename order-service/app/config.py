import os
PORT=int(os.getenv("PORT","8003"));DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./orders.db")
JWT_SECRET=os.getenv("JWT_SECRET","replace-this-development-secret")
USER_SERVICE_URL=os.getenv("USER_SERVICE_URL","http://localhost:8001")
PRODUCT_SERVICE_URL=os.getenv("PRODUCT_SERVICE_URL","http://localhost:8002")
PAYMENT_SERVICE_URL=os.getenv("PAYMENT_SERVICE_URL","http://localhost:8004")

INTERNAL_SERVICE_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN","local-internal-token")
