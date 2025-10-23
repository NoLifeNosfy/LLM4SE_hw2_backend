from pydantic import BaseModel, Json
from typing import Any, Dict, List, Literal, Optional
from uuid import UUID
import datetime

# --- Event Models ---
class EventBase(BaseModel):
    title: str
    start_time: Optional[datetime.time] = None
    end_time: Optional[datetime.time] = None
    type: str
    budget: Optional[float] = None
    details: Optional[Json] = None
    day_index: int
    location_id: Optional[UUID] = None


class EventCreate(EventBase):
    pass

class Event(EventBase):
    id: UUID
    trip_id: UUID
    expense: Optional[float] = None
    metadata: Optional[Json] = None

    class Config:
        orm_mode = True

# --- Trip Models ---
class TripBase(BaseModel):
    title: str
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    total_budget: Optional[float] = None
    currency: Optional[str] = None
    metadata: Optional[str] = None

class TripCreate(TripBase):
    pass

class Trip(TripBase):
    id: UUID
    user_id: UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        orm_mode = True



# --- Location Models ---

class GeoJSONPoint(BaseModel):
    type: Literal["Point"] = "Point"
    coordinates: List[float]
    
class Location(BaseModel):
    id: UUID
    name: str
    address: Optional[str]
    geom: Optional[GeoJSONPoint] = None  # GeoJSON 格式
    place_id: Optional[str] = None
    type: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


#  --- route models ---
class Route(BaseModel):
    id: UUID
    trip_id: UUID
    from_event_id: UUID
    to_event_id: UUID
    mode: str  # plane / train / bus / car / walk
    distance: Optional[int]
    duration: Optional[int]
    budget: Optional[float]
    geometry: Optional[Dict[str, Any]] = None  # GeoJSON LineString
    details: Optional[Dict[str, Any]] = None

