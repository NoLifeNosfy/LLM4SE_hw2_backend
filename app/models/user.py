from pydantic import BaseModel, EmailStr, Json
from typing import Optional
from uuid import UUID
import datetime

class UserBase(BaseModel):
    email: EmailStr
    preferences: Optional[Json] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: UUID
    created_at: datetime.datetime

    class Config:
        orm_mode = True
