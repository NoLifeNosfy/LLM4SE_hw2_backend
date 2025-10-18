from pydantic import BaseModel, Json
from typing import List, Optional
from uuid import UUID
import datetime

# --- Event Models ---
class EventBase(BaseModel):
    description: str
    start_time: Optional[datetime.time] = None
    end_time: Optional[datetime.time] = None
    type: str
    budgeted_amount: Optional[float] = None
    details: Optional[Json] = None

class EventCreate(EventBase):
    pass

class Event(EventBase):
    id: UUID
    day_id: UUID

    class Config:
        orm_mode = True

# --- Day Models ---
class DayBase(BaseModel):
    day_number: int
    date: datetime.date
    theme: Optional[str] = None

class DayCreate(DayBase):
    events: List[EventCreate] = []

class Day(DayBase):
    id: UUID
    trip_id: UUID
    events: List[Event] = []

    class Config:
        orm_mode = True

# --- Trip Models ---
class TripBase(BaseModel):
    name: str
    destination: str
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    total_budget: Optional[float] = None
    currency: Optional[str] = None
    notes: Optional[str] = None

class TripCreate(TripBase):
    days: List[DayCreate] = []

class Trip(TripBase):
    id: UUID
    user_id: UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime
    days: List[Day] = []

    class Config:
        orm_mode = True
