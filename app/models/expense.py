from pydantic import BaseModel
from typing import Optional
from uuid import UUID
import datetime

class ExpenseBase(BaseModel):
    amount: float
    category: str
    description: Optional[str] = None
    expense_date: datetime.date

class ExpenseCreate(ExpenseBase):
    trip_id: UUID
    day_id: Optional[UUID] = None
    event_id: Optional[UUID] = None

class Expense(ExpenseBase):
    id: UUID
    trip_id: UUID
    day_id: Optional[UUID] = None
    event_id: Optional[UUID] = None
    created_at: datetime.datetime

    class Config:
        orm_mode = True
