from fastapi import APIRouter, HTTPException
from uuid import UUID

from app.models.trip import LocationDO, LocationCreate
from app.services.location_service import (
    create_location as create_location_service,
    get_location_by_id,
    search_locations_by_name,
    update_location_by_id,
    upsert_location as upsert_location_service,
    delete_location_by_id,
)

router = APIRouter()

@router.post('/locations', response_model=LocationDO, status_code=201)
def create_location(location_create: LocationCreate):
    return create_location_service(location_create)

@router.get('/locations/{location_id}', response_model=LocationDO)
def get_location(location_id: UUID):
    location = get_location_by_id(location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location

@router.get('/locations', response_model=list[LocationDO])
def search_locations(name: str = None):
    return search_locations_by_name(name)

@router.put('/locations/{location_id}', response_model=LocationDO)
def update_location(location_id: UUID, location_update: LocationCreate):
    updated_location = update_location_by_id(location_id, location_update)
    if not updated_location:
        raise HTTPException(status_code=404, detail="Location not found")
    return updated_location

@router.post('/locations/upsert', response_model=LocationDO, status_code=200)
def upsert_location(location_create: LocationCreate):
    return upsert_location_service(location_create)

@router.delete('/locations/{location_id}', status_code=204)
def delete_location(location_id: UUID):
    success = delete_location_by_id(location_id)
    if not success:
        raise HTTPException(status_code=404, detail="Location not found")
    return