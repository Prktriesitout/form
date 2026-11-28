
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(
        min_length=10,
        max_length=20,
        pattern=r"^[+0-9\s()-]+$"
    )
    designation: str = Field(min_length=2, max_length=100)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str
    designation: str
    ai_joke: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
