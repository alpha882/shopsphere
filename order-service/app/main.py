from fastapi import FastAPI,Depends,HTTPException,Header,Request
from sqlalchemy.orm import Session
from jose import jwt,JWTError
import httpx
from .database import Base,engine,get_db
from .models import Order,OrderItem
from .schemas import OrderIn
from .config import JWT_SECRET,USER_SERVICE_URL,PRODUCT_SERVICE_URL,PAYMENT_SERVICE_URL,INTERNAL_SERVICE_TOKEN
app=FastAPI(title="Order Service");Base.metadata.create_all(bind=engine)
def actor(authorization:str=Header(default="")):
 if not authorization.startswith("Bearer "):raise HTTPException(401,"Missing bearer token")
 try:return jwt.decode(authorization[7:],JWT_SECRET,algorithms=["HS256"])
 except JWTError:raise HTTPException(401,"Invalid token")
def serialize(o):return {"id":o.id,"user_id":o.user_id,"total":o.total,"status":o.status,"payment_id":o.payment_id,"created_at":o.created_at.isoformat() if o.created_at else None,"items":[{"product_id":i.product_id,"product_name":i.product_name,"unit_price":i.unit_price,"quantity":i.quantity} for i in o.items]}
def get_order_or_404(oid,db):
 o=db.query(Order).filter(Order.id==oid).first()
 if not o:raise HTTPException(404,"Order not found")
 return o
@app.post("/orders")
def create(body:OrderIn,request:Request,data=Depends(actor),db:Session=Depends(get_db)):
 if not body.items:raise HTTPException(400,"Cart is empty")
 headers={"Authorization":"Bearer "+""} # Internal identity lookup uses the caller token below
 # Validate user exists using user service and original token is forwarded by gateway
 try:
  with httpx.Client(timeout=8) as c:
   # Token claims are verified locally; user service lookup is still performed as required.
   u=c.get(f"{USER_SERVICE_URL}/users/{data['sub']}",headers={"Authorization": request.headers.get("authorization","")})
   if u.status_code!=200:raise HTTPException(401,"User validation failed")
 except AttributeError: pass
 except httpx.HTTPError: raise HTTPException(503,"User service unavailable")
 lines=[];total=0.0;deducted=[]
 try:
  with httpx.Client(timeout=10) as c:
   for line in body.items:
    r=c.get(f"{PRODUCT_SERVICE_URL}/products/{line.product_id}")
    if r.status_code!=200:raise HTTPException(404,f"Product {line.product_id} not found")
    p=r.json()
    if p["stock"]<line.quantity:raise HTTPException(409,f"Out of stock: {p['name']}")
    lines.append((p,line.quantity));total+=float(p["price"])*line.quantity
   for p,q in lines:
    r=c.put(f"{PRODUCT_SERVICE_URL}/products/{p['id']}/stock",json={"quantity":q},headers={"X-Internal-Token":INTERNAL_SERVICE_TOKEN})
    if r.status_code!=200:raise HTTPException(409,r.json().get("detail","Stock update failed"))
    deducted.append((p['id'],q))
  o=Order(user_id=int(data["sub"]),total=round(total,2),status="PENDING")
  db.add(o);db.commit();db.refresh(o)
  for p,q in lines:db.add(OrderItem(order_id=o.id,product_id=p["id"],product_name=p["name"],unit_price=p["price"],quantity=q))
  db.commit();db.refresh(o)
  with httpx.Client(timeout=10) as c:
   pr=c.post(f"{PAYMENT_SERVICE_URL}/payments",json={"order_id":o.id,"amount":o.total,**body.payment.model_dump()})
  if pr.status_code!=200:
   o.status="PENDING";db.commit()
   # compensate stock after a declined/failed payment
   with httpx.Client(timeout=8) as c:
    for pid,q in deducted: c.put(f"{PRODUCT_SERVICE_URL}/products/{pid}/stock/restore",json={"quantity":q},headers={"X-Internal-Token":INTERNAL_SERVICE_TOKEN})
   raise HTTPException(pr.status_code,pr.json().get("detail","Payment failed"))
  o.payment_id=pr.json()["id"];o.status="PAID";db.commit();db.refresh(o);return serialize(o)
 except HTTPException:raise
 except httpx.HTTPError:raise HTTPException(503,"A dependent service is unavailable")
@app.get("/orders")
def all_orders(data=Depends(actor),db:Session=Depends(get_db)):
 if data.get("role")!="ADMIN":raise HTTPException(403,"Admin access required")
 return [serialize(o) for o in db.query(Order).all()]
@app.get("/orders/user/{user_id}")
def user_orders(user_id:int,data=Depends(actor),db:Session=Depends(get_db)):
 if int(data["sub"])!=user_id and data.get("role")!="ADMIN":raise HTTPException(403,"Not allowed")
 return [serialize(o) for o in db.query(Order).filter(Order.user_id==user_id).order_by(Order.id.desc()).all()]
@app.get("/orders/{oid}")
def order_detail(oid:int,data=Depends(actor),db:Session=Depends(get_db)):
 o=get_order_or_404(oid,db)
 if o.user_id!=int(data["sub"]) and data.get("role")!="ADMIN":raise HTTPException(403,"Not allowed")
 return serialize(o)
@app.put("/orders/{oid}/cancel")
def cancel(oid:int,data=Depends(actor),db:Session=Depends(get_db)):
 o=get_order_or_404(oid,db)
 if o.user_id!=int(data["sub"]) and data.get("role")!="ADMIN":raise HTTPException(403,"Not allowed")
 if o.status!="PAID":raise HTTPException(400,"Only paid orders can be cancelled")
 try:
  with httpx.Client(timeout=8) as c:
   if o.payment_id:
    rr=c.post(f"{PAYMENT_SERVICE_URL}/payments/{o.payment_id}/refund")
    if rr.status_code!=200:raise HTTPException(502,"Refund failed")
   for item in o.items:c.put(f"{PRODUCT_SERVICE_URL}/products/{item.product_id}/stock/restore",json={"quantity":item.quantity},headers={"X-Internal-Token":INTERNAL_SERVICE_TOKEN})
 except httpx.HTTPError:raise HTTPException(503,"Could not contact payment or product service")
 o.status="CANCELLED";db.commit();db.refresh(o);return serialize(o)
@app.get("/health")
def health():return {"status":"ok"}
