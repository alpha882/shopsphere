from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from passlib.context import CryptContext
from .database import Base, engine, get_db, SessionLocal
from .models import User
from .schemas import RegisterIn, LoginIn, UserOut, TokenOut
from .config import JWT_SECRET, JWT_ALGORITHM, ADMIN_EMAIL, ADMIN_PASSWORD
app = FastAPI(title="User Service")
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
Base.metadata.create_all(bind=engine)
def seed_admin():
    db=SessionLocal()
    try:
        if not db.query(User).filter(User.email==ADMIN_EMAIL).first():
            db.add(User(name="Shop Admin", email=ADMIN_EMAIL, password_hash=pwd.hash(ADMIN_PASSWORD), role="ADMIN")); db.commit()
    finally: db.close()
seed_admin()
def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)):
    if not authorization.startswith("Bearer "): raise HTTPException(401,"Missing bearer token")
    try:
        data=jwt.decode(authorization[7:], JWT_SECRET, algorithms=[JWT_ALGORITHM]); uid=int(data["sub"])
    except (JWTError, ValueError, KeyError): raise HTTPException(401,"Invalid or expired token")
    user=db.query(User).filter(User.id==uid).first()
    if not user: raise HTTPException(401,"User not found")
    return user
def admin(user=Depends(current_user)):
    if user.role!="ADMIN": raise HTTPException(403,"Admin access required")
    return user
def token_for(user):
    payload={"sub":str(user.id),"email":user.email,"role":user.role,"exp":datetime.now(timezone.utc)+timedelta(hours=12)}
    return jwt.encode(payload,JWT_SECRET,algorithm=JWT_ALGORITHM)
@app.post("/users/register", response_model=UserOut)
def register(body:RegisterIn, db:Session=Depends(get_db)):
    if len(body.password)<8: raise HTTPException(400,"Password must be at least 8 characters")
    if db.query(User).filter(User.email==body.email).first(): raise HTTPException(409,"Email is already registered")
    u=User(name=body.name.strip(),email=body.email,password_hash=pwd.hash(body.password),role="CUSTOMER")
    db.add(u); db.commit(); db.refresh(u); return u
@app.post("/users/login",response_model=TokenOut)
def login(body:LoginIn,db:Session=Depends(get_db)):
    u=db.query(User).filter(User.email==body.email).first()
    if not u or not pwd.verify(body.password,u.password_hash): raise HTTPException(401,"Invalid email or password")
    return {"access_token":token_for(u),"user":u}
@app.get("/users/me",response_model=UserOut)
def me(user=Depends(current_user)): return user
@app.get("/users",response_model=list[UserOut])
def users(_:User=Depends(admin),db:Session=Depends(get_db)): return db.query(User).all()
@app.get("/users/{user_id}",response_model=UserOut)
def get_user(user_id:int, actor:User=Depends(current_user),db:Session=Depends(get_db)):
    if actor.id!=user_id and actor.role!="ADMIN": raise HTTPException(403,"Not allowed")
    u=db.query(User).filter(User.id==user_id).first()
    if not u: raise HTTPException(404,"User not found")
    return u
@app.get("/health")
def health(): return {"status":"ok"}
