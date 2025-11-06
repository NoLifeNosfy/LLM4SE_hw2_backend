import json
import random
from datetime import timedelta, datetime
from uuid import uuid4

from dateutil.parser import parse as parse_date
from haversine import haversine, Unit

from openai import OpenAI

from app.ai.session_state import session
from app.core.config import settings
from app.core.supabase_client import get_user
from app.models.trip import Event, TripCreate
from app.services.map_service import geocoding, get_location_poi_by_name, get_distance_matrix
from app.services.trip_service import create_trip

client = OpenAI(
    api_key=settings.QWEN_API_KEY,
    base_url='https://dashscope.aliyuncs.com/compatible-mode/v1'
)

DEFAULT_DAYS = 7


# -----------------------
# 解析用户自然语言为结构化需求
# -----------------------
def parse_user_request(user_input: str) -> dict:
    """
        使用 LLM 将用户的自然语言旅行请求解析为标准化 JSON 字段。
    """

    system = (
        "You are a travel planning assistant. Parse the user's request into JSON with keys: "
        "destination_raw, destination_level (one of country/province/city/poi/unknown), days (int or null), "
        "start_date (ISO date or null), origin (city or null), budget(CNY), preferences (object with interests, pace). "
        "Return strictly valid JSON only."
    )
    user = f"User request: {user_input}"

    resp = client.chat.completions.create(
        model="qwen-flash",  # 根据实际可用模型调整
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        max_tokens=400,
        temperature=0.0,
    )

    # 提取文本并解析 JSON
    text = resp.choices[0].message.content.strip()
    try:
        parsed = json.loads(text)
    except Exception as e:
        raise RuntimeError(f"Failed to parse LLM output as JSON. Raw output:\n{text}") from e

    return parsed


# -----------------------
# 2) 当目的地为大区域或出发地缺失时的处理
# -----------------------
def decompose_region_if_needed(parsed_request: dict) -> dict:
    """
    如果 destination_level 表示是 country/province/unknown，则请求 LLM 给出 top cities
    并基于用户的 days 分配每个城市的停留天数（简单策略）。
    """
    level = parsed_request.get("destination_level")
    dest = parsed_request.get("destination_raw")
    days = parsed_request.get("days") or DEFAULT_DAYS

    if level in ("country", "province", "unknown"):
        prompt = (
            f"User wants to visit '{dest}' for {days} days.  "
            f"Here's user needs: {parsed_request.get('preferences', {})}. "
            "Propose up to 3 cities (ordered) in that area suitable for a multi-city trip, "
            "and split the days among them. Return JSON: {cities: [{name, suggested_days, reason}]}"
            "Return strictly valid JSON only."
        )
        resp = client.chat.completions.create(
            model="qwen3-max",
            messages=[
                {"role": "system", "content": "You are a helpful travel region decomposer."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=300,
        )
        out = resp.choices[0].message.content.strip()
        try:
            j = json.loads(out)
        except Exception:
            # 简单回退：按常见模板拆分（非常保守）
            j = {
                "cities": [
                    {"name": f"{dest} Capital", "suggested_days": max(1, days // 2), "reason": "Main hub"},
                    {"name": f"{dest} Scenic1", "suggested_days": max(1, days // 3), "reason": "Scenic"},
                ]
            }
        parsed_request["decomposed_cities"] = j["cities"]
    else:
        parsed_request["decomposed_cities"] = [{"name": parsed_request.get("destination_raw"), "suggested_days": parsed_request.get("days") or DEFAULT_DAYS, "reason": "single city"}]

    return parsed_request


# 估算城市间距
def estimate_city_distance(decomposed_cities: dict) -> list[float]:
    distances = []
    if decomposed_cities.get("decomposed_cities"):
        cities = decomposed_cities["decomposed_cities"]
        lng, lat = getCityPoi(cities[0].get('name'))

        i = 1
        while i < len(cities):
            lng_, lat_ = getCityPoi(cities[i]['name'])
            distance = haversine((lng, lat), (lng_, lat_), unit=Unit.KILOMETERS)
            distances.append(distance)
            lnt, lat = lng_, lat_

    return distances


def getCityPoi(city:str):
    res = geocoding(city)
    if "result" in res:
        return res["result"]["location"]["lat"], res["result"]["location"]["lng"]

    return None, None


def estimate_city_durations(distances: list[float]) -> list[dict]:
    durations = []
    for distance in distances:
        durations.append(estimate_transport_mode_km(distance))
    return durations

# 简单城际交通模式估算（距离/时间 -> mode）
# -----------------------
def estimate_transport_mode_km(distance_km: float) -> dict:
    """
    经验规则：
      <150 km -> rail/car/bus
      150-800 km -> high-speed rail / flight
      >800 km -> flight
    返回 dict: {mode, time_hours}
    """
    if distance_km < 150:
        return {"mode": "train/bus/car", "time_hours": max(0.5, distance_km / 60.0)}
    elif distance_km < 800:
        # 高铁或短途航班
        return {"mode": "high_speed_train_or_flight", "time_hours": max(1.0, distance_km / 200.0)}
    else:
        return {"mode": "flight", "time_hours": max(1.0, distance_km / 700.0)}

# ========== AI 生成城市景点 ==========
def ai_generate_spots(city: str,  days: int, preferences: dict, ):
    """
    LLM 生成景点信息：名称、游玩时长、美食推荐。
    """
    prompt = f"""
    你是一个旅行规划师，请为城市“{city}”生成适合 {days or DEFAULT_DAYS} 天游玩的景点清单。用户偏好如下:{preferences}
    输出为 JSON 数组，每个元素包含：
    - name: 景点名称
    - duration_min: 建议游玩时长（分钟）
    - budget: 预算
    - note: 附近美食或餐饮推荐（简短）
    不要包含解释文字。
    """
    resp = client.chat.completions.create(
        model="qwen3-max",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
    )

    out = resp.choices[0].message.content.strip()

    try:
        j = json.loads(out)
    except Exception:
        j = []

    return j


def build_city_plan(city, spots, days):
    """
    调用大模型生成按天划分的计划（
    """
    spot_list = "\n".join([f"- {s['name']}（预计游玩{s['duration_min']}分钟）" for s in spots])
    prompt = f"""
    你是专业旅行规划师。
    城市：{city}
    景点清单：
    {spot_list}

    请根据地理位置、游玩时长和常识距离，规划为 {days} 天行程。
    要求：
    1. 同一区域景点尽量安排在同一天。
    2. 每天总时长约 8-10 小时。
    3. 若某景点需要一整天游玩（如游乐园、登山、自然公园等），请单独成一天。
    4. 在适当时间预留午餐（12:00左右）和晚餐（18:00左右）。
    5. 请输出为 JSON，其中days字段为列表，包含每天的计划，每天包含：
       - day 
       - activities: [ {{"time":"09:00-11:00","spot":"浅草寺","note":"推荐浅草寺人形烧"}} ]
       - accommodation
    """
    resp = client.chat.completions.create(
        model="qwen3-max",
        messages=[{"role":"user","content":prompt}],
        response_format={"type":"json_object"}
    )
    out = resp.choices[0].message.content.strip()

    try:
        j = json.loads(out)
    except Exception:
        j = []

    return j


# -----------------------
# 主流程示例
# -----------------------
def plan_from_nl(nl_request: str):
    # 1. parse user input
    parsed = parse_user_request(nl_request)
    print("Parsed request:", json.dumps(parsed, ensure_ascii=False, indent=2))

    # 2. if destination is broad or unknown, decompose
    parsed = decompose_region_if_needed(parsed)

    # 3. 估算城市间距离
    city_distance = estimate_city_distance(parsed)
    city_durations = estimate_city_durations(city_distance)

    for city_duration in city_durations:
        print(city_duration)

    # 4. 规划每天
    all_city_plans = []
    for city in parsed.get("decomposed_cities"):
        print(f"📍 正在规划 {city.get('name')} 的行程 ...")
        spots = ai_generate_spots(city.get('name'),city.get('suggested_days'),  parsed.get('preferences') )

        city_plan = build_city_plan(city.get('name'), spots, city.get('suggested_days'))
        city_plan['city'] = city.get('name')

        all_city_plans.append(city_plan)

    print("\n🧳 最终行程规划：\n")
    for city_plan in all_city_plans:
        for day_idx, day in enumerate(city_plan.get('days')):
            print(f"--- 第 {day_idx} 天 · {city_plan.get('city')} ---")
            for p in day["activities"]:
                print(f"➡ {p['spot']}（游览 {p['time']} 分钟）")
                if p["note"]:
                    print(f" {p['note']}")
            print(f"🏨 晚上入住：{day['accommodation']}")
            print()

    # 5. 存数据库
    user_id = session.user_id
    # todo: create at trip object and save into the database

    for city_plan in all_city_plans:
        for day_idx, day in enumerate(city_plan.get('days')):
            for p in day["activities"]:
#                 todo: create event objects and save into database


