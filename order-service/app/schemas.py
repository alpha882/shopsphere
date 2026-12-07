from pydantic import BaseModel,Field
class OrderLineIn(BaseModel):product_id:int;quantity:int=Field(gt=0,le=50)
class CardIn(BaseModel):card_number:str;cardholder:str;expiry:str;cvv:str
class OrderIn(BaseModel):items:list[OrderLineIn];payment:CardIn
class ItemOut(BaseModel):product_id:int;product_name:str;unit_price:float;quantity:int
class OrderOut(BaseModel):id:int;user_id:int;total:float;status:str;payment_id:int|None;created_at:str|None;items:list[ItemOut]
