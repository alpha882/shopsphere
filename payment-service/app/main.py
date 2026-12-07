import re
from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy.orm import Session
from .database import Base,engine,get_db
from .models import Payment
from .schemas import PaymentIn,PaymentOut
app=FastAPI(title="Payment Service");Base.metadata.create_all(bind=engine)
@app.post("/payments",response_model=PaymentOut)
def pay(body:PaymentIn,db:Session=Depends(get_db)):
 digits=re.sub(r"\D","",body.card_number)
 if len(digits)!=16 or not body.cardholder.strip() or not re.fullmatch(r"\d{2}/\d{2}",body.expiry) or not re.fullmatch(r"\d{3,4}",body.cvv): raise HTTPException(400,"Invalid card details")
 if digits!="4242424242424242": raise HTTPException(402,"Payment declined. Use the demo test card.")
 p=Payment(order_id=body.order_id,amount=body.amount,cardholder=body.cardholder.strip(),last4=digits[-4:],status="PAID")
 db.add(p);db.commit();db.refresh(p);return p
@app.get("/payments/order/{order_id}",response_model=PaymentOut)
def by_order(order_id:int,db:Session=Depends(get_db)):
 p=db.query(Payment).filter(Payment.order_id==order_id).first()
 if not p: raise HTTPException(404,"Payment not found")
 return p
@app.get("/payments/{payment_id}",response_model=PaymentOut)
def get_payment(payment_id:int,db:Session=Depends(get_db)):
 p=db.query(Payment).filter(Payment.id==payment_id).first()
 if not p: raise HTTPException(404,"Payment not found")
 return p
@app.post("/payments/{payment_id}/refund",response_model=PaymentOut)
def refund(payment_id:int,db:Session=Depends(get_db)):
 p=db.query(Payment).filter(Payment.id==payment_id).first()
 if not p: raise HTTPException(404,"Payment not found")
 if p.status=="PAID": p.status="REFUNDED";db.commit();db.refresh(p)
 return p
@app.get("/health")
def health():return {"status":"ok"}
