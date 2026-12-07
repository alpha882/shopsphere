from pydantic import BaseModel,Field
class PaymentIn(BaseModel): order_id:int;amount:float=Field(gt=0);card_number:str;cardholder:str;expiry:str;cvv:str
class PaymentOut(BaseModel): id:int;order_id:int;amount:float;cardholder:str;last4:str;status:str
