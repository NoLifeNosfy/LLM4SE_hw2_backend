from pydantic import BaseModel, Json, field_validator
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
    expense: Optional[float] = None

    @field_validator("details", mode="before")
    def force_json_string(cls, v: Any):
        # 如果传进来的是 dict，就转成字符串
        if isinstance(v, dict):
            import json
            return json.dumps(v)
        return v

class EventCreate(EventBase):
    pass



class Event(EventBase):
    id: UUID
    trip_id: UUID
    metadata: Optional[Json] = None


# --- Trip Models ---
class TripBase(BaseModel):
    title: str
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    total_budget: Optional[float] = None
    currency: Optional[str] = None
    metadata: Optional[Json] = None

    @field_validator("metadata", mode="before")
    def force_json_string(cls, v: Any):
        # 如果传进来的是 dict，就转成字符串
        if isinstance(v, dict):
            import json
            return json.dumps(v)
        return v

class TripCreate(TripBase):
    pass

class Trip(TripBase):
    id: UUID
    user_id: UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime

# --- Location Models ---
class LocationBase(BaseModel):
    name: str
    address: Optional[str]
    lng: Optional[float] = None
    lat: Optional[float] = None
    place_id: Optional[str] = None
    type: Optional[str] = None
    metadata: Optional[Json] = None

    @field_validator("metadata", mode="before")
    def force_json_string(cls, v: Any):
        # 如果传进来的是 dict，就转成字符串
        if isinstance(v, dict):
            import json
            return json.dumps(v)
        return v

class LocationCreate(LocationBase):
    pass

class LocationDO(LocationBase):
    id: UUID


class Location(BaseModel):
    id: UUID
    name: Optional[str] = None
    address: Optional[str] = None
    geom: Optional[str] = None
    place_id: Optional[str] = None
    type: Optional[str] = None
    metadata: Optional[Json] = None

    @field_validator("metadata", mode="before")
    def force_json_string(cls, v: Any):
        # 如果传进来的是 dict，就转成字符串
        if isinstance(v, dict):
            import json
            return json.dumps(v)
        return v

#  --- route models ---

class Point(BaseModel):
    lat: float
    lng: float

class RouteBase(BaseModel):
    from_event_id: UUID
    to_event_id: UUID
    mode: str
    distance: Optional[int]
    duration: Optional[int]
    budget: Optional[float]
    geometry: Optional[List[Point]] = None
    details: Optional[str] = None

class RouteCreate(RouteBase):
    pass

class Route(RouteBase):
    id: UUID
    trip_id: UUID