from sqlalchemy import Column,Integer,String,Float,DateTime
from datetime import datetime,timezone
from .database import Base
class Payment(Base):
 __tablename__="payments"
 id=Column(Integer,primary_key=True,index=True);order_id=Column(Integer,index=True,nullable=False);amount=Column(Float,nullable=False);cardholder=Column(String(120),nullable=False);last4=Column(String(4),nullable=False);status=Column(String(20),default="PAID",nullable=False);created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc))
