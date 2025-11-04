import shapely
from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID, uuid4

from shapely import wkb
from shapely.geometry.point import Point

from app.models.trip import LocationDO, LocationCreate, LocationBase, Location
from app.core.supabase_client import fetch_objects, upsert_object, delete_object

router = APIRouter()

@router.post('/locations', response_model=LocationDO, status_code=201)
def create_location(location_create: LocationCreate):
    locationDO = LocationDO(id= uuid4(), **location_create.model_dump())
    location = location_to_db(locationDO)
    created_location = upsert_object(location)
    return db_to_location(created_location)

@router.get('/locations/{location_id}', response_model=LocationDO)
def get_location(location_id: UUID):
    location_db = fetch_objects(Location, {'id': location_id})
    if not location_db:
        raise HTTPException(status_code=404, detail="Location not found")
    return db_to_location(location_db[0])

@router.get('/locations', response_model=list[LocationDO])
def search_locations(name: str = None):
    filters = {}
    if name:
        filters['name'] = name
    location_dbs = fetch_objects(Location, filters)
    result = []

    for location_db in location_dbs:
        location = db_to_location(location_db)
        result.append(location)
    return result

@router.put('/locations/{location_id}', response_model=LocationDO)
def update_location(location_id: UUID, location_update: LocationCreate):
    location = fetch_objects(Location, {'id': location_id})
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")

    new_location = LocationDO(id= location_id, **location_update.model_dump())
    new_location_db = location_to_db(new_location)

    updated_location_data = location[0].model_copy(update=new_location_db.model_dump(exclude_unset=True))
    updated_location = upsert_object(updated_location_data)
    return db_to_location(Location(**(updated_location[0])))

@router.post('/locations/upsert', response_model=LocationDO, status_code=200)
def upsert_location(location_create: LocationCreate):
    # Search for existing location by name and address
    filters = {'name': location_create.name, 'address': location_create.address}
    existing_locations = fetch_objects(Location, filters)

    if existing_locations:
        # Update existing location
        existing_location = existing_locations[0]
        
        # Create a LocationDO from the request data, but use the existing location's ID
        location_do = LocationDO(id=existing_location.id, **location_create.model_dump())
        
        # Convert to the database model for updating
        location_db_update = location_to_db(location_do)
        
        # Merge the updates into the existing model data
        updated_location_data = existing_location.model_copy(update=location_db_update.model_dump(exclude_unset=True))
        
        # Perform the upsert (which will update the existing record)
        upserted_location = upsert_object(updated_location_data)
        
        # Convert the result back to a LocationDO to return
        return db_to_location(Location(**(upserted_location[0])))
    else:
        # Create a new location
        new_location_do = LocationDO(id=uuid4(), **location_create.model_dump())
        new_location_db = location_to_db(new_location_do)
        created_location = upsert_object(new_location_db)
        return db_to_location(Location(**(created_location[0])))

@router.delete('/locations/{location_id}', status_code=204)
def delete_location(location_id: UUID):
    location = fetch_objects(Location, {'id': location_id})
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    delete_object(LocationDO, location_id)
    return

def location_to_db(loc: LocationDO) -> Location:
    geom = None
    if loc.lat is not None and loc.lng is not None:
        point = Point(loc.lng, loc.lat)
        geom = wkb.dumps(point, hex=True, srid=4326)
    return Location(
        id=loc.id,
        name=loc.name,
        address=loc.address,
        geom=geom,
        place_id=loc.place_id,
        type=loc.type,
        metadata=loc.metadata
    )

def db_to_location(db: Location) -> LocationDO:
    lng = None
    lat = None
    if db.geom:
        binary_wkb = bytes.fromhex(db.geom)
        point = shapely.from_wkb(binary_wkb)
        lng = point.x
        lat = point.y

    return LocationDO(
        id=db.id,
        name=db.name,
        address=db.address,
        lat=lat,
        lng=lng,
        place_id=db.place_id,
        type=db.type,
        metadata=db.metadata
    )
