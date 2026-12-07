from fastapi import FastAPI,Depends,HTTPException,Header
from sqlalchemy.orm import Session
from jose import jwt,JWTError
from .database import Base,engine,get_db,SessionLocal
from .models import Product
from .schemas import ProductIn,ProductOut,StockChange
from .config import JWT_SECRET, INTERNAL_SERVICE_TOKEN
app=FastAPI(title="Product Service"); Base.metadata.create_all(bind=engine)
def actor(authorization:str=Header(default="")):
 if not authorization.startswith("Bearer "): raise HTTPException(401,"Missing bearer token")
 try: return jwt.decode(authorization[7:],JWT_SECRET,algorithms=["HS256"])
 except JWTError: raise HTTPException(401,"Invalid token")
def admin(data=Depends(actor)):
 if data.get("role")!="ADMIN": raise HTTPException(403,"Admin access required")
 return data
@app.on_event("startup")
def seed():
 db=SessionLocal()
 try:
  if db.query(Product).count()==0:
   rows=[("Wireless Headphones","Comfortable over-ear headphones with clear sound.",2499,18),("Smart Watch","Fitness tracking, notifications and long battery life.",3299,12),("Mechanical Keyboard","Compact mechanical keyboard for work and play.",4199,9),("USB-C Hub","Multiport hub with HDMI and USB connectivity.",1599,25),("Desk Lamp","Adjustable LED lamp with warm and cool modes.",999,30),("Laptop Stand","Aluminium ergonomic adjustable stand.",1299,16),("Bluetooth Speaker","Portable speaker with rich stereo sound.",1899,14),("Power Bank","10000mAh fast-charging power bank.",1399,20)]
   db.add_all([Product(name=n,description=d,price=p,stock=s) for n,d,p,s in rows]); db.commit()
 finally: db.close()
@app.get("/products",response_model=list[ProductOut])
def list_products(db:Session=Depends(get_db)): return db.query(Product).order_by(Product.id).all()
@app.get("/products/{pid}",response_model=ProductOut)
def get_product(pid:int,db:Session=Depends(get_db)):
 p=db.query(Product).filter(Product.id==pid).first()
 if not p: raise HTTPException(404,"Product not found")
 return p
@app.post("/products",response_model=ProductOut)
def create(body:ProductIn,_=Depends(admin),db:Session=Depends(get_db)):
 p=Product(**body.model_dump());db.add(p);db.commit();db.refresh(p);return p
@app.put("/products/{pid}",response_model=ProductOut)
def update(pid:int,body:ProductIn,_=Depends(admin),db:Session=Depends(get_db)):
 p=db.query(Product).filter(Product.id==pid).first()
 if not p: raise HTTPException(404,"Product not found")
 for k,v in body.model_dump().items(): setattr(p,k,v)
 db.commit();db.refresh(p);return p
@app.delete("/products/{pid}")
def delete(pid:int,_=Depends(admin),db:Session=Depends(get_db)):
 p=db.query(Product).filter(Product.id==pid).first()
 if not p: raise HTTPException(404,"Product not found")
 db.delete(p);db.commit();return {"message":"Product deleted"}
@app.put("/products/{pid}/stock")
def reduce_stock(pid:int,body:StockChange,x_internal_token:str=Header(default=""),db:Session=Depends(get_db)):
 if x_internal_token!=INTERNAL_SERVICE_TOKEN: raise HTTPException(403,"Internal service authentication required")
 p=db.query(Product).filter(Product.id==pid).with_for_update().first()
 if not p: raise HTTPException(404,"Product not found")
 if p.stock<body.quantity: raise HTTPException(409,"Out of stock")
 p.stock-=body.quantity;db.commit();return {"id":p.id,"stock":p.stock}
@app.put("/products/{pid}/stock/restore")
def restore_stock(pid:int,body:StockChange,x_internal_token:str=Header(default=""),db:Session=Depends(get_db)):
 if x_internal_token!=INTERNAL_SERVICE_TOKEN: raise HTTPException(403,"Internal service authentication required")
 p=db.query(Product).filter(Product.id==pid).first()
 if not p: raise HTTPException(404,"Product not found")
 p.stock+=body.quantity;db.commit();return {"id":p.id,"stock":p.stock}
@app.get("/health")
def health(): return {"status":"ok"}
