from sqlalchemy import Column, Integer, String, Float
from database import Base
class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(160), nullable=False)
    description = Column(String(1000), default="")
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)
