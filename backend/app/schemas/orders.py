
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


class OrderItemResponse(BaseModel):
    id: UUID
    dish_id: str
    dish_name: str
    quantity: int
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: UUID
    user_id: UUID
    status: str
    total_amount: float
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = {"from_attributes": True}


class OrderPreviewItem(BaseModel):
    dish_id: str
    dish_name: str
    quantity: int
    unit_price: float
    subtotal: float


class OrderPreviewResponse(BaseModel):
    confirmation_id: UUID
    expires_at: datetime
    items: list[OrderPreviewItem]
    total_amount: float
    requires_extra_confirmation: bool


class PlaceOrderRequest(BaseModel):
    confirmation_id: UUID
    user_confirmed: bool
    high_value_confirmed: bool = False
