from uuid import UUID, uuid4
import datetime

from app.core.supabase_client import fetch_objects, upsert_object, delete_object
from app.models.trip import Trip, TripCreate


def get_trips_by_userid(user_id: UUID):
    trips = fetch_objects(Trip, {'user_id': user_id})
    return trips


def get_trip_by_id(trip_id: UUID, user_id: UUID):
    trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user_id})
    return trip[0] if trip else None


def create_trip(trip_create: TripCreate, user_id: UUID):
    new_trip = Trip(
        id=uuid4(),
        user_id=user_id,
        created_at=datetime.datetime.now(),
        updated_at=datetime.datetime.now(),
        **trip_create.model_dump()
    )
    created_trip = upsert_object(new_trip)
    return Trip(**(created_trip[0]))


def update_trip_by_id(trip_id: UUID, trip_update: TripCreate, user_id: UUID):
    existing_trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user_id})
    if not existing_trip:
        return None

    updated_trip_data = existing_trip[0].model_copy(update=trip_update.model_dump(exclude_unset=True))
    updated_trip_data.updated_at = datetime.datetime.now()

    updated_trip = upsert_object(updated_trip_data)
    return Trip(**(updated_trip[0]))


def delete_trip_by_id(trip_id: UUID, user_id: UUID):
    existing_trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user_id})
    if not existing_trip:
        return False
    delete_object(Trip, trip_id)
    return True
