from pydantic import BaseModel,ConfigDict,Field
class ProductIn(BaseModel): name:str; description:str=""; price:float=Field(gt=0); stock:int=Field(ge=0)
class ProductOut(ProductIn): model_config=ConfigDict(from_attributes=True); id:int
class StockChange(BaseModel): quantity:int=Field(gt=0)
