from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import Product
from schemas import ProductCreate, ProductUpdate, ProductOut, StockChange
from auth import current_user, require_admin

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Product Service")

@app.on_event("startup")
def seed_products():
    db = next(get_db())
    try:
        if db.query(Product).count() == 0:
            db.add_all([
                Product(name="Wireless Mouse", description="Ergonomic wireless mouse", price=599.0, stock_quantity=50),
                Product(name="Mechanical Keyboard", description="Compact mechanical keyboard", price=2499.0, stock_quantity=25),
                Product(name="USB-C Hub", description="6-in-1 USB-C hub", price=1299.0, stock_quantity=40),
            ])
            db.commit()
    finally: db.close()

@app.get("/products", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).order_by(Product.id).all()

@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product: raise HTTPException(404, "Product not found")
    return product

@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), actor=Depends(current_user)):
    require_admin(actor)
    product = Product(**payload.model_dump())
    db.add(product); db.commit(); db.refresh(product)
    return product

@app.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db), actor=Depends(current_user)):
    require_admin(actor)
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product: raise HTTPException(404, "Product not found")
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(product, key, value)
    db.commit(); db.refresh(product)
    return product

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db), actor=Depends(current_user)):
    require_admin(actor)
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product: raise HTTPException(404, "Product not found")
    db.delete(product); db.commit()
    return {"message": "Product deleted"}

@app.put("/products/{product_id}/stock", response_model=ProductOut)
def change_stock(product_id: int, payload: StockChange, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).with_for_update().first()
    if not product: raise HTTPException(404, "Product not found")
    new_stock = product.stock_quantity + payload.delta
    if new_stock < 0: raise HTTPException(409, "Insufficient stock")
    product.stock_quantity = new_stock
    db.commit(); db.refresh(product)
    return product
