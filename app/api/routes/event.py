from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID, uuid4

from app.api.deps import get_current_user
from app.models.trip import Event, EventCreate, Trip
from app.core.supabase_client import fetch_objects, upsert_object, delete_object
from app.models.user import User

router = APIRouter()

def check_trip_owner(trip_id: UUID, user: User):
    trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found or you don't have permission to access it.")

@router.post('/trips/{trip_id}/events', response_model=Event, status_code=201)
def add_event_to_trip(trip_id: UUID, event: EventCreate, user: User = Depends(get_current_user)):
    check_trip_owner(trip_id, user)
    new_event = Event(id=uuid4(), trip_id=trip_id, **event.model_dump())
    created_event = upsert_object(new_event)
    return Event(**(created_event[0]))

@router.get('/trips/{trip_id}/events', response_model=list[Event])
def get_events_for_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    check_trip_owner(trip_id, user)
    events = fetch_objects(Event, {'trip_id': trip_id})
    return events

@router.get('/events/{event_id}', response_model=Event)
def get_event(event_id: UUID, user: User = Depends(get_current_user)):
    event_data = fetch_objects(Event, {'id': event_id}, {'day_index':'asc', 'start_time':'asc', 'end_time':'asc'})
    if not event_data:
        raise HTTPException(status_code=404, detail="Event not found")
    event = event_data[0]
    check_trip_owner(event.trip_id, user)
    return event

@router.put('/events/{event_id}', response_model=Event)
def update_event(event_id: UUID, event_update: EventCreate, user: User = Depends(get_current_user)):
    event_data = fetch_objects(Event, {'id': event_id})
    if not event_data:
        raise HTTPException(status_code=404, detail="Event not found")
    existing_event = event_data[0]
    check_trip_owner(existing_event.trip_id, user)
    
    updated_event_data = existing_event.model_copy(update=event_update.model_dump(exclude_unset=True))
    updated_event = upsert_object(updated_event_data)
    return Event(**(updated_event[0]))

@router.delete('/events/{event_id}', status_code=204)
def delete_event(event_id: UUID, user: User = Depends(get_current_user)):
    event_data = fetch_objects(Event, {'id': event_id})
    if not event_data:
        raise HTTPException(status_code=404, detail="Event not found")
    existing_event = event_data[0]
    check_trip_owner(existing_event.trip_id, user)
    
    delete_object(Event, event_id)
    return
