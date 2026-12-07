from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime,timezone
from .database import Base
class Order(Base):
 __tablename__="orders"
 id=Column(Integer,primary_key=True,index=True);user_id=Column(Integer,index=True,nullable=False);total=Column(Float,nullable=False);status=Column(String(20),default="PENDING");payment_id=Column(Integer,nullable=True);created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc));items=relationship("OrderItem",cascade="all, delete-orphan",lazy="joined")
class OrderItem(Base):
 __tablename__="order_items"
 id=Column(Integer,primary_key=True);order_id=Column(Integer,ForeignKey("orders.id"));product_id=Column(Integer);product_name=Column(String(160));unit_price=Column(Float);quantity=Column(Integer)
