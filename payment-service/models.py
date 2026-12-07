from sqlalchemy import Column, Integer, Float, String
from database import Base
class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, unique=True, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    card_last4 = Column(String(4), nullable=False)
    cardholder_name = Column(String(120), nullable=False)
    status = Column(String(20), nullable=False)
