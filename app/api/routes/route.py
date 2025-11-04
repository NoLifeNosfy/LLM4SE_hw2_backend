import json

from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from app.api.deps import get_current_user
from app.api.routes.location import get_location
from app.services.map_service import direction
from app.models.trip import Route, RouteCreate, Trip, Event, Location, Point
from app.core.supabase_client import fetch_objects, upsert_object, delete_object
from app.models.user import User
from uuid import uuid4

router = APIRouter()

def check_trip_owner(trip_id: UUID, user: User):
    trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found or you don't have permission to access it.")

@router.post('/trips/{trip_id}/routes', response_model=Route, status_code=201)
def add_route_to_trip(trip_id: UUID, route: RouteCreate, user: User = Depends(get_current_user)):
    check_trip_owner(trip_id, user)
    new_route = Route(id=uuid4(), trip_id=trip_id, **route.model_dump())
    created_route = upsert_object(new_route)
    return Route(**(created_route[0]))

@router.get('/trips/{trip_id}/routes', response_model=list[Route])
def get_routes_for_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    check_trip_owner(trip_id, user)
    routes = fetch_objects(Route, {'trip_id': trip_id})
    return routes

@router.get('/routes/{route_id}', response_model=Route)
def get_route(route_id: UUID, user: User = Depends(get_current_user)):
    route_data = fetch_objects(Route, {'id': route_id})
    if not route_data:
        raise HTTPException(status_code=404, detail="Route not found")
    route = route_data[0]
    check_trip_owner(route.trip_id, user)
    return route

@router.put('/routes/{route_id}', response_model=Route)
def update_route(route_id: UUID, route_update: RouteCreate, user: User = Depends(get_current_user)):
    route_data = fetch_objects(Route, {'id': route_id})
    if not route_data:
        raise HTTPException(status_code=404, detail="Route not found")
    existing_route = route_data[0]
    check_trip_owner(existing_route.trip_id, user)
    
    updated_route_data = existing_route.model_copy(update=route_update.model_dump(exclude_unset=True))
    updated_route = upsert_object(updated_route_data)
    return Route(**(updated_route[0]))

@router.delete('/routes/{route_id}', status_code=204)
def delete_route(route_id: UUID, user: User = Depends(get_current_user)):
    route_data = fetch_objects(Route, {'id': route_id})
    if not route_data:
        raise HTTPException(status_code=404, detail="Route not found")
    existing_route = route_data[0]
    check_trip_owner(existing_route.trip_id, user)
    
    delete_object(Route, route_id)
    return

@router.get('/trips/{trip_id}/gen_route', response_model=Route)
def generate_route(trip_id:UUID, start_id: UUID, end_id: UUID, mode: str):
    start_event = fetch_objects(Event, {'id': start_id})[0]
    end_event = fetch_objects(Event, {'id': end_id})[0]
    if not start_event.location_id or not end_event.location_id:
        return None

    start_location = get_location(start_event.location_id)
    end_location = get_location(end_event.location_id)

    result = direction(mode, start_location.lat, start_location.lng, end_location.lat, end_location.lng)
    if result and result["status"] == 0:
        route_json = result["result"]["routes"][0]
        distance = route_json["distance"]
        duration = route_json["duration"]
        budget = route_json["taxi_fee"]
        details = route_json["tag"]
        route = Route(id = uuid4(), trip_id = trip_id, from_event_id=start_event.id, to_event_id=end_event.id, mode = mode, distance=distance, duration=duration, budget=budget, details=details)
        points = parse_paths(route_json["steps"])
        route.geometry = points
        upsert_object(route)
        return route
    return None


def parse_paths(steps):
    all_points = []  # 存储所有路径点

    for step in steps:
        path_str = step["path"]
        points = []

        # 以分号分隔经纬度对
        for coord in path_str.split(";"):
            lng, lat = map(float, coord.split(","))
            points.append(Point(lat=lat, lng=lng))

        all_points.extend(points)  # 把这一段的点加入总路线中

    return all_points