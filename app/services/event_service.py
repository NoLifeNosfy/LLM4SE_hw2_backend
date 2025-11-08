from uuid import UUID, uuid4

from fastapi import HTTPException

from app.models.trip import Event, EventCreate, Trip
from app.core.supabase_client import fetch_objects, upsert_object, delete_object

def check_trip_owner(trip_id: UUID, user_id: UUID):
    trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user_id})
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found or you don't have permission to access it.")

def add_event_to_trip(trip_id: UUID, event: EventCreate, user_id: UUID) -> Event:
    check_trip_owner(trip_id, user_id)
    new_event = Event(id=uuid4(), trip_id=trip_id, **event.model_dump())
    created_event = upsert_object(new_event)
    return Event(**(created_event[0]))

def get_events_for_trip(trip_id: UUID, user_id: UUID) -> list[Event]:
    check_trip_owner(trip_id, user_id)
    events = fetch_objects(Event, {'trip_id': trip_id}, order_by={'day_index':'asc', 'start_time':'asc'})
    return events

def get_event_by_id(event_id: UUID, user_id: UUID) -> Event | None:
    event_data = fetch_objects(Event, {'id': event_id}, {'day_index':'asc', 'start_time':'asc', 'end_time':'asc'})
    if not event_data:
        return None
    event = event_data[0]
    check_trip_owner(event.trip_id, user_id)
    return event

def update_event_by_id(event_id: UUID, event_update: EventCreate, user_id: UUID) -> Event | None:
    event_data = fetch_objects(Event, {'id': event_id})
    if not event_data:
        return None
    existing_event = event_data[0]
    check_trip_owner(existing_event.trip_id, user_id)
    
    updated_event_data = existing_event.model_copy(update=event_update.model_dump(exclude_unset=True))
    updated_event = upsert_object(updated_event_data)
    return Event(**(updated_event[0]))

def delete_event_by_id(event_id: UUID, user_id: UUID) -> bool:
    event_data = fetch_objects(Event, {'id': event_id})
    if not event_data:
        return False
    existing_event = event_data[0]
    check_trip_owner(existing_event.trip_id, user_id)
    
    delete_object(Event, event_id)
    return True