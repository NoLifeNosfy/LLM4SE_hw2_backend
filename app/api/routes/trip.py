from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID, uuid4
import datetime

from app.api.deps import get_current_user
from app.models.trip import Trip, TripCreate
from app.core.supabase_client import fetch_objects, upsert_object, delete_object
from app.models.user import User

router = APIRouter()

@router.get('/trips', response_model=list[Trip])
def get_trips(user: User = Depends(get_current_user)):
    """
    Retrieve all trips for the current user.
    """
    user_id = user.id
    trips = fetch_objects(Trip, {'user_id': user_id})
    return trips

@router.get('/trips/{trip_id}', response_model=Trip)
def get_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    """
    Retrieve a single trip by its ID.
    """
    trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip[0]

@router.post('/trips', response_model=Trip, status_code=201)
def add_trip(trip: TripCreate, user: User = Depends(get_current_user)):
    """
    Add a new trip.
    """
    new_trip = Trip(
            id=uuid4(),
        user_id=user.id,
        created_at=datetime.datetime.now(),
        updated_at=datetime.datetime.now(),
        **trip.model_dump()
    )
    created_trip = upsert_object(new_trip)
    return Trip(**(created_trip[0]))

@router.put('/trips/{trip_id}', response_model=Trip)
def update_trip(trip_id: UUID, trip_update: TripCreate, user: User = Depends(get_current_user)):
    """
    Update an existing trip.
    """
    existing_trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user.id})
    if not existing_trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    updated_trip_data = existing_trip[0].model_copy(update=trip_update.model_dump(exclude_unset=True))
    updated_trip_data.updated_at = datetime.datetime.now()
    
    updated_trip = upsert_object(updated_trip_data)
    return Trip(**(updated_trip[0]))

@router.delete('/trips/{trip_id}', status_code=204)
def delete_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    """
    Delete a trip.
    """
    existing_trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user.id})
    if not existing_trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    delete_object(Trip, trip_id)
    return
