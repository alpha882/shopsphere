from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx
from database import Base, engine, get_db
from models import Order, OrderItem
from schemas import OrderCreate, OrderOut
from config import settings
from auth import current_user, require_admin

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Order Service")

def headers_for(actor):
    # Forward the caller's JWT so downstream services can verify the same identity.
    return {"Authorization": f"Bearer {actor['_token']}"}

@app.post("/orders", response_model=OrderOut, status_code=201)
def place_order(payload: OrderCreate, db: Session = Depends(get_db), actor=Depends(current_user)):
    if actor["role"] != "CUSTOMER": raise HTTPException(403, "Only customers can place orders")
    token = actor.pop("_token", None)
    auth_headers = {"Authorization": f"Bearer {token}"} if token else {}
    with httpx.Client(timeout=15.0) as client:
        user_resp = client.get(f"{settings.USER_SERVICE_URL}/users/{actor['id']}", headers=auth_headers)
        if user_resp.status_code != 200: raise HTTPException(400, "Could not verify customer with user-service")
        checked, total = [], 0.0
        for item in payload.items:
            resp = client.get(f"{settings.PRODUCT_SERVICE_URL}/products/{item.product_id}")
            if resp.status_code != 200: raise HTTPException(404, f"Product {item.product_id} not found")
            product = resp.json()
            if product["stock_quantity"] < item.quantity:
                raise HTTPException(409, f"Insufficient stock for {product['name']}")
            checked.append((product, item.quantity))
            total += product["price"] * item.quantity

        order = Order(user_id=actor["id"], total_amount=round(total, 2), status="PENDING")
        db.add(order); db.commit(); db.refresh(order)
        changed = []
        try:
            for product, quantity in checked:
                stock = client.put(f"{settings.PRODUCT_SERVICE_URL}/products/{product['id']}/stock",
                                   json={"delta": -quantity})
                if stock.status_code != 200: raise HTTPException(409, stock.text)
                changed.append((product["id"], quantity))
                db.add(OrderItem(order_id=order.id, product_id=product["id"],
                                 product_name=product["name"], unit_price=product["price"], quantity=quantity))
            db.commit()
            pay = client.post(f"{settings.PAYMENT_SERVICE_URL}/payments",
                json={"order_id": order.id, "amount": round(total, 2),
                      "card_number": payload.card_number, "cardholder_name": payload.cardholder_name,
                      "cvv": payload.cvv}, headers=auth_headers)
            if pay.status_code not in (200, 201):
                raise HTTPException(402, "Payment failed; order was cancelled")
            order.status = "PAID"
            db.commit(); db.refresh(order)
            return order
        except Exception:
            db.rollback()
            for product_id, quantity in changed:
                client.put(f"{settings.PRODUCT_SERVICE_URL}/products/{product_id}/stock",
                           json={"delta": quantity})
            order = db.query(Order).filter(Order.id == order.id).first()
            if order:
                order.status = "CANCELLED"; db.commit()
            raise

@app.get("/orders/user/{user_id}", response_model=list[OrderOut])
def user_orders(user_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    if actor["role"] != "ADMIN" and actor["id"] != user_id:
        raise HTTPException(403, "You can only view your own orders")
    return db.query(Order).filter(Order.user_id == user_id).order_by(Order.id.desc()).all()

@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order: raise HTTPException(404, "Order not found")
    if actor["role"] != "ADMIN" and actor["id"] != order.user_id:
        raise HTTPException(403, "You can only view your own orders")
    return order

@app.get("/orders", response_model=list[OrderOut])
def list_orders(db: Session = Depends(get_db), actor=Depends(current_user)):
    require_admin(actor)
    return db.query(Order).order_by(Order.id.desc()).all()

@app.put("/orders/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order: raise HTTPException(404, "Order not found")
    if actor["role"] != "ADMIN" and actor["id"] != order.user_id:
        raise HTTPException(403, "You can only cancel your own orders")
    if order.status not in ("PENDING", "PAID"):
        raise HTTPException(409, "Order cannot be cancelled")
    with httpx.Client(timeout=15.0) as client:
        if order.status == "PAID":
            payment = client.get(f"{settings.PAYMENT_SERVICE_URL}/payments/order/{order.id}",
                                 headers={"Authorization": f"Bearer {actor['_token']}"})
            if payment.status_code == 200:
                p = payment.json()
                refund = client.post(f"{settings.PAYMENT_SERVICE_URL}/payments/{p['id']}/refund",
                                     headers={"Authorization": f"Bearer {actor['_token']}"})
                if refund.status_code != 200: raise HTTPException(409, "Refund failed; order not cancelled")
        for item in order.items:
            client.put(f"{settings.PRODUCT_SERVICE_URL}/products/{item.product_id}/stock",
                       json={"delta": item.quantity})
    order.status = "CANCELLED"; db.commit(); db.refresh(order)
    return order
