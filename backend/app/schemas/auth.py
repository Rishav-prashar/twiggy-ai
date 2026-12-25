from pydantic import BaseModel, EmailStr, Field

from uuid import UUID


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    dietary_preferences: list[str] = []
    allergies: list[str] = []


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    is_active: bool
    dietary_preferences: list[str]
    allergies: list[str]

    model_config = {"from_attributes": True}
