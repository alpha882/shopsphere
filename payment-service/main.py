from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import Payment
from schemas import PaymentCreate, PaymentOut, RefundOut
from auth import current_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Payment Service")

@app.post("/payments", response_model=PaymentOut, status_code=201)
def create_payment(payload: PaymentCreate, db: Session = Depends(get_db), actor=Depends(current_user)):
    existing = db.query(Payment).filter(Payment.order_id == payload.order_id).first()
    if existing: raise HTTPException(409, "A payment already exists for this order")
    # Demo simulation: numbers ending in 0000 decline; all others succeed.
    success = not payload.card_number.endswith("0000")
    payment = Payment(order_id=payload.order_id, amount=payload.amount,
                      card_last4=payload.card_number[-4:], cardholder_name=payload.cardholder_name,
                      status="SUCCESS" if success else "FAILED")
    db.add(payment); db.commit(); db.refresh(payment)
    if not success: raise HTTPException(402, "Payment declined (demo card rule)")
    return payment

@app.get("/payments/order/{order_id}", response_model=PaymentOut)
def get_payment_for_order(order_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    payment = db.query(Payment).filter(Payment.order_id == order_id).first()
    if not payment: raise HTTPException(404, "Payment not found")
    return payment

@app.get("/payments/{payment_id}", response_model=PaymentOut)
def get_payment(payment_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment: raise HTTPException(404, "Payment not found")
    return payment

@app.post("/payments/{payment_id}/refund", response_model=RefundOut)
def refund_payment(payment_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment: raise HTTPException(404, "Payment not found")
    if payment.status != "SUCCESS": raise HTTPException(409, "Only successful payments can be refunded")
    payment.status = "REFUNDED"; db.commit(); db.refresh(payment)
    return {"message": "Refund processed", "payment": payment}
