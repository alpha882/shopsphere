import os
PORT=int(os.getenv("PORT","8004")); DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./payments.db")
