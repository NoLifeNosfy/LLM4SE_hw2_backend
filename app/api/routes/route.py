from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from app.api.deps import get_current_user
from app.models.trip import Route, RouteCreate
from app.models.user import User
from app.services.route_service import (
    add_route_to_trip as add_route_to_trip_service,
    get_routes_for_trip as get_routes_for_trip_service,
    get_route_by_id,
    update_route_by_id,
    delete_route_by_id,
    generate_route_from_events,
)

router = APIRouter()

@router.post('/trips/{trip_id}/routes', response_model=Route, status_code=201)
def add_route_to_trip(trip_id: UUID, route: RouteCreate, user: User = Depends(get_current_user)):
    return add_route_to_trip_service(trip_id, route, user.id)

@router.get('/trips/{trip_id}/routes', response_model=list[Route])
def get_routes_for_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    return get_routes_for_trip_service(trip_id, user.id)

@router.get('/routes/{route_id}', response_model=Route)
def get_route(route_id: UUID, user: User = Depends(get_current_user)):
    route = get_route_by_id(route_id, user.id)
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route

@router.put('/routes/{route_id}', response_model=Route)
def update_route(route_id: UUID, route_update: RouteCreate, user: User = Depends(get_current_user)):
    updated_route = update_route_by_id(route_id, route_update, user.id)
    if not updated_route:
        raise HTTPException(status_code=404, detail="Route not found")
    return updated_route

@router.delete('/routes/{route_id}', status_code=204)
def delete_route(route_id: UUID, user: User = Depends(get_current_user)):
    success = delete_route_by_id(route_id, user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Route not found")
    return

@router.get('/trips/{trip_id}/gen_route', response_model=Route)
def generate_route(trip_id: UUID, start_id: UUID, end_id: UUID, mode: str, user: User = Depends(get_current_user)):
    route = generate_route_from_events(trip_id, start_id, end_id, mode, user.id)
    if not route:
        raise HTTPException(status_code=400, detail="Could not generate route")
    return route