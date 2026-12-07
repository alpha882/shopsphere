from pydantic import BaseModel, Field, ConfigDict
class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1)
    card_number: str = Field(min_length=12, max_length=19, pattern=r"^[0-9]+$")
    cardholder_name: str = Field(min_length=1, max_length=120)
    cvv: str = Field(min_length=3, max_length=4, pattern=r"^[0-9]+$")
class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    product_name: str
    unit_price: float
    quantity: int
class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    total_amount: float
    status: str
    items: list[OrderItemOut]
