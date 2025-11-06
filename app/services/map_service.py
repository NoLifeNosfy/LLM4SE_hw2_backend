import requests
from app.core.config import settings
from app.models.trip import LocationDO
from uuid import uuid4

def geocoding(address: str):
    url = "https://api.map.baidu.com/geocoding/v3/"

    params = {
        "address": address,
        "output": "json",
        "ak": settings.BAIDU_MAP_AK,
    }
    response = requests.get(url=url, params=params)
    if response:
        return response.json()
    return None

def region_search(query: str, region: str, type: str):
    url = "https://api.map.baidu.com/place/v3/region"
    params = {
        "query": query,
        "type": type,
        "region": region,
        "output": "json",
        "ak": settings.BAIDU_MAP_AK,
    }
    response = requests.get(url=url, params=params)
    if response:
        return response.json()
    return None


def around_search(query: str, lat:float, lng: float, type: str):
    location = str(lat)+","+ str(lng)
    url = "https://api.map.baidu.com/place/v3/around"
    params = {
        "query": query,
        "type": type,
        "location": location,
        "output": "json",
        "ak": settings.BAIDU_MAP_AK,
    }
    response = requests.get(url=url, params=params)
    if response:
        return response.json()
    return None


def direction(mode: str, origin_lat: float, origin_lng: float, dest_lat: float, dest_lng: float):
    url = "https://api.map.baidu.com/direction/v2/"+mode
    modes = ["driving", "riding", "walking", "transit"]
    if mode not in modes:
        return None

    origin = str(origin_lat)+","+ str(origin_lng)
    destination = str(dest_lat)+","+ str(dest_lng)
    params = {
        "origin": origin,
        "destination": destination,
        "output": "json",
        "ak": settings.BAIDU_MAP_AK,
    }
    response = requests.get(url=url, params=params)
    if response:
        return response.json()
    return None

def search_locations_baidu(query: str, region: str) -> list[LocationDO]:
    api_key = settings.BAIDU_MAP_AK
    url = "https://api.map.baidu.com/place/v3/region"
    params = {
        "query": query,
        "region": region,
        "output": "json",
        "ak": api_key,
        "page_size": 10 # Limit to 10 results as requested
    }

    response = requests.get(url, params=params)
    response.raise_for_status() # Raise an exception for HTTP errors
    data = response.json()

    locations = []
    if data.get("status") == 0 and "results" in data:
        for result in data["results"]:
            location_data = {
                "id": uuid4(), # Generate a new UUID for each result
                "name": result.get("name"),
                "address": result.get("address"),
                "lat": result.get("location", {}).get("lat"),
                "lng": result.get("location", {}).get("lng"),
                "place_id": result.get("uid"),
                "type": result.get("detail_info", {}).get("type"),
                "metadata": {
                    "province": result.get("province"),
                    "city": result.get("city"),
                    "area": result.get("area"),
                    "telephone": result.get("telephone"),
                }
            }
            locations.append(LocationDO(**location_data))

    return locations

def get_location_poi_by_name(place_name: str, city_name=None):
    api_key = settings.BAIDU_MAP_AK
    url = "https://api.map.baidu.com/place/v3/region"
    params = {
        "query": place_name,
        "region": city_name or "",
        "output": "json",
        "ak": api_key,
        "page_size": 1  # Limit to 10 results as requested
    }

    response = requests.get(url, params=params)
    response.raise_for_status()  # Raise an exception for HTTP errors
    data = response.json()

    if data['results']:
        loc = data["results"][0]["location"]
        return loc["lat"], loc["lng"]
    return None, None


def get_distance_matrix(points, mode):
    if mode not in ["driving", "riding", "walking"]:
        raise RuntimeError("mode must be driving, riding or walking")

    url = 'https://api.map.baidu.com/routematrix/v2/'+mode

    origins = "|".join([f"{p['lat']},{p['lng']}" for p in points])
    destinations = origins  # 自身矩阵

    params = {
        "origins": origins,
        "destinations": destinations,
        "ak": settings.BAIDU_MAP_AK,
    }

    r = requests.get(url, params=params).json()
    n = len(points)
    dist_matrix = [[0] * n for _ in range(n)]
    if "result" in r:
        idx = 0
        for i in range(n):
            for j in range(n):
                if i == j:
                    dist_matrix[i][j] = 0
                else:
                    dist_matrix[i][j] = r["result"][idx]["distance"]["value"]  # 单位：米
                idx += 1
    return dist_matrix