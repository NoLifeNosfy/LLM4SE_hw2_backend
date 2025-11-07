import pytest

from app.ai.generate_trip import plan_from_nl, save_trip_to_db
from app.ai.orchestrator import run_ai_agent
from app.ai.session_state import session
from app.services.map_service import get_location_poi_by_name
from app.services.trip_service import get_trips_by_userid


def test_ai():
    session.user_id = 'c2536e58-6678-43c1-9d14-7aafa68ed053'
    run_ai_agent("我目前有哪些旅行计划？")
    print(session.memory)


def test_plan():
    session.user_id = 'c2536e58-6678-43c1-9d14-7aafa68ed053'
    plan_from_nl("我想去成都旅游7天，时间是2026年元旦节。我的预算大约5000元，我希望多参观一些自然景观。请帮我规划行程")


def test_get_location():
    get_location_poi_by_name("白鹭湾湿地公园", '成都')


def test5():
    get_trips_by_userid('c2536e58-6678-43c1-9d14-7aafa68ed053')
