from fastapi import APIRouter, HTTPException
from app.services import map_service
from app.models.trip import LocationDO

router = APIRouter()

@router.get("/map/geocoding")
def geocoding(address: str):
    result = map_service.geocoding(address)
    if result and result["status"] == 0:
        return result['result']
    else:
        raise HTTPException(status_code=400, detail="Geocoding failed")

@router.get("/map/region_search")
def region_search(query: str, region: str, type: str):
    result = map_service.region_search(query, region, type)
    if result and result["status"] == 0:
        return result['result']
    else:
        raise HTTPException(status_code=400, detail="Region search failed")

@router.get("/map/around_search")
def around_search(query: str, lat: float, lng: float, type: str):
    result = map_service.around_search(query, lat, lng, type)
    if result and result["status"] == 0:
        return result['result']
    else:
        raise HTTPException(status_code=400, detail="Around search failed")

@router.get("/map/direction")
def direction(mode: str, origin_lat: float, origin_lng: float, dest_lat: float, dest_lng: float):
    result = map_service.direction(mode, origin_lat, origin_lng, dest_lat, dest_lng)
    if result and result["status"] == 0:
        return result['result']
    else:
        raise HTTPException(status_code=400, detail="Direction failed")

@router.get("/map/search_locations", response_model=list[LocationDO])
def search_locations(query: str, region: str):
    locations = map_service.search_locations_baidu(query, region)
    if locations:
        return locations
    else:
        raise HTTPException(status_code=400, detail="Location search failed")