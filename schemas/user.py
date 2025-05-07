from typing import Optional
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    id: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    name: Optional[str] = None


class UserCreate(UserBase):
    email: EmailStr
    password: str
    name: str


class User(UserBase):
    created_at: Optional[int] = None
    updated_at: Optional[int] = None
