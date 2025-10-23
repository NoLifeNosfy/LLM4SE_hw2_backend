from pydantic import BaseModel, EmailStr, Json
from typing import Optional
from uuid import UUID

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: UUID
    preferences: Optional[Json] = None


