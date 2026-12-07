from pydantic import BaseModel, Field, ConfigDict
class PaymentCreate(BaseModel):
    order_id: int = Field(gt=0)
    amount: float = Field(gt=0)
    card_number: str = Field(min_length=12, max_length=19, pattern=r"^[0-9]+$")
    cardholder_name: str = Field(min_length=1, max_length=120)
    cvv: str = Field(min_length=3, max_length=4, pattern=r"^[0-9]+$")
class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    amount: float
    card_last4: str
    cardholder_name: str
    status: str
class RefundOut(BaseModel):
    message: str
    payment: PaymentOut
