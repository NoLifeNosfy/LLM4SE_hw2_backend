import pytest

from app.ai.orchestrator import run_ai_agent
from app.ai.session_state import session

def test_ai():
    session.user_id = 'c2536e58-6678-43c1-9d14-7aafa68ed053'
    run_ai_agent("我目前有哪些旅行计划？")
    print(session.memory)