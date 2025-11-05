from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from app.api.deps import get_current_user
from app.models.trip import Event, EventCreate
from app.models.user import User
from app.services.event_service import (
    add_event_to_trip as add_event_to_trip_service,
    get_events_for_trip as get_events_for_trip_service,
    get_event_by_id,
    update_event_by_id,
    delete_event_by_id,
)

router = APIRouter()

@router.post('/trips/{trip_id}/events', response_model=Event, status_code=201)
def add_event_to_trip(trip_id: UUID, event: EventCreate, user: User = Depends(get_current_user)):
    return add_event_to_trip_service(trip_id, event, user.id)

@router.get('/trips/{trip_id}/events', response_model=list[Event])
def get_events_for_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    return get_events_for_trip_service(trip_id, user.id)

@router.get('/events/{event_id}', response_model=Event)
def get_event(event_id: UUID, user: User = Depends(get_current_user)):
    event = get_event_by_id(event_id, user.id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@router.put('/events/{event_id}', response_model=Event)
def update_event(event_id: UUID, event_update: EventCreate, user: User = Depends(get_current_user)):
    updated_event = update_event_by_id(event_id, event_update, user.id)
    if not updated_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return updated_event

@router.delete('/events/{event_id}', status_code=204)
def delete_event(event_id: UUID, user: User = Depends(get_current_user)):
    success = delete_event_by_id(event_id, user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Event not found")
    return
