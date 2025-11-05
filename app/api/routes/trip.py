from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from app.api.deps import get_current_user
from app.models.trip import Trip, TripCreate
from app.models.user import User
from app.services.trip_service import (
    get_trips_by_userid,
    get_trip_by_id,
    create_trip,
    update_trip_by_id,
    delete_trip_by_id,
)

router = APIRouter()

@router.get('/trips', response_model=list[Trip])
def get_trips(user: User = Depends(get_current_user)):
    """
    Retrieve all trips for the current user.
    """
    return get_trips_by_userid(user.id)

@router.get('/trips/{trip_id}', response_model=Trip)
def get_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    """
    Retrieve a single trip by its ID.
    """
    trip = get_trip_by_id(trip_id, user.id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip

@router.post('/trips', response_model=Trip, status_code=201)
def add_trip(trip: TripCreate, user: User = Depends(get_current_user)):
    """
    Add a new trip.
    """
    return create_trip(trip, user.id)

@router.put('/trips/{trip_id}', response_model=Trip)
def update_trip(trip_id: UUID, trip_update: TripCreate, user: User = Depends(get_current_user)):
    """
    Update an existing trip.
    """
    updated_trip = update_trip_by_id(trip_id, trip_update, user.id)
    if not updated_trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return updated_trip

@router.delete('/trips/{trip_id}', status_code=204)
def delete_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    """
    Delete a trip.
    """
    success = delete_trip_by_id(trip_id, user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Trip not found")
    return