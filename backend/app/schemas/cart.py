
from uuid import UUID
from pydantic import BaseModel, Field


class CartItemCreate(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1)


class CartItemResponse(BaseModel):
    id: UUID
    dish_id: str
    dish_name: str
    quantity: int
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class CartResponse(BaseModel):
    id: UUID
    user_id: UUID
    items: list[CartItemResponse] = []
    total_amount: float

    model_config = {"from_attributes": True}
