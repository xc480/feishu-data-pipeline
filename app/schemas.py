from pydantic import BaseModel

class ProductResponse(BaseModel):
    record_id: str
    name: str
    price: float
    last_modified_time: int
    model_config = {"from_attributes": True}