import json
from typing import List, Dict, Any
from openai import OpenAI
import app.ai.function_defs.trip_funcs as trip_funcs
import app.ai.function_defs.event_funcs as event_funcs
import app.ai.function_defs.location_funcs as location_funcs
import app.ai.function_defs.route_funcs as route_funcs
from app.core.config import settings
from app.ai.session_state import session

client = OpenAI(
    api_key=settings.QWEN_API_KEY,
    base_url='https://dashscope.aliyuncs.com/compatible-mode/v1'
)


# ==== 定义函数分类 ====
FUNCTION_MODULES = {
    "trip": trip_funcs.FUNCTIONS,
    "location": location_funcs.FUNCTIONS,
    "route": route_funcs.FUNCTIONS,
    "event": event_funcs.FUNCTIONS,
    "none": []
}

# ==== Memory 管理 ====
MAX_MEMORY_LEN = 10
MAX_TOKENS = 2000


def append_memory(role: str, content: str):
    """在 session memory 中追加对话记录"""
    if not hasattr(session, "memory"):
        session.memory = []
    session.memory.append({"role": role, "content": content})
    # 控制长度
    if len(session.memory) > MAX_MEMORY_LEN:
        session.memory = session.memory[-MAX_MEMORY_LEN:]


# ==== 主调用逻辑 ====
def run_ai_agent(user_input: str) -> str:
    """
    Function Orchestrator 主流程
    1. 检测意图
    2. 动态加载函数
    3. 调用 function calling
    4. 执行实际函数
    """
    category = detect_intent(user_input)
    available_functions = FUNCTION_MODULES[category]

    print(f"✅ 检测意图: {category} (可用函数 {len(available_functions)} 个)")

    # 检测是否要生成旅程细节
    if category == "trip":
        granularity = detect_trip_granularity(user_input)
        if granularity == "full_plan":
            #todo: create trip + generate trip
            return "Trip and details generated"

    system_context = f"""你是一个旅行规划助手，根据用户输入以及当前系统状态，选择并调用函数完成任务。
        当前用户ID: {session.user_id}
        当前正在编辑的旅行ID: {session.current_trip_id}
        你必须基于这些上下文做出决策。
        """

    # ==== 组装消息 ====
    messages = [{"role": "system", "content": system_context}]
    if hasattr(session, "memory"):
        messages.extend(session.memory)
    messages.append({"role": "user", "content": user_input})

    args = {
        'model': 'qwen3-max',
        'messages': messages,
        'temperature': 0.2,
        'max_tokens': MAX_TOKENS,
    }

    if len(available_functions) > 0:
        args.update({
            'tools': available_functions,
            'tool_choice': 'auto'
        })

    # ==== 调用模型 ====
    response = client.chat.completions.create(**args)

    message = response.choices[0].message
    append_memory("user", user_input)

    # ====如果模型选择调用函数 ====
    if message.tool_calls:
        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            print(f"🛠 调用函数: {func_name}, 参数: {args}")

            module = {
                "trip": trip_funcs,
                "event": event_funcs,
                "route": route_funcs,
                "location": location_funcs
            }[category]
            func = getattr(module, func_name)
            result = func(**args)

            # 保存函数结果
            append_memory("assistant", f"函数调用 {func_name} 结果: {result}")

            # 把结果反馈回模型，让它生成自然语言
            follow_up = client.chat.completions.create(
                model="qwen3-max",
                messages=[
                    {"role": "system", "content": "你是旅行助手，请用自然语言总结函数执行结果"},
                    {"role": "user", "content": f"用户请求: {user_input}"},
                    {"role": "assistant", "content": f"函数执行结果: {result}"}
                ],
                temperature=0.4
            )
            summary = follow_up.choices[0].message.content
            append_memory("assistant", summary)
            return summary

    else:
        # 无函数调用时，直接返回文本输出
        append_memory("assistant", message.content)
        return message.content


def detect_trip_granularity(user_input: str) -> str:
    """
    判断用户是只想创建Trip对象，还是想生成完整行程。
    返回值: "meta_only" 或 "full_plan"
    """
    prompt = """
    你是一个意图识别器。
    根据用户输入，判断是否需要生成完整旅行计划：
    - 如果用户仅仅说要创建、保存、建立一个旅行，不要求安排细节，则输出 "meta_only"
    - 如果用户说要“规划”、“制定”、“帮我安排”、“生成行程”等，则输出 "full_plan"
    只输出类别字符串。
    """
    resp = client.chat.completions.create(
        model="qwen-flash",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": user_input}
        ],
        temperature=0.2
    )
    intent = resp.choices[0].message.content.strip().lower()
    return "full_plan" if "full" in intent else "meta_only"


# ==== 意图识别 ====
def detect_intent(user_input: str) -> str:
    # 调用一个轻量模型识别用户意图属于哪个模块
    system_prompt = """你是一个意图分类器。根据用户输入，判断用户主要想操作哪一类数据。如果用户的要求不涉及数据查询和更新，输出"none"：
    可选类别：trip, event, location, route, none
    只输出类别名称。"""

    resp = client.chat.completions.create(
        model="qwen-flash",  # 小模型即可
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
        temperature=0.2
    )

    category = resp.choices[0].message.content.strip().lower()

    supported_categorys = ["trip", "event", "location", "route", "none"]

    for supported_category in supported_categorys:
        if supported_category in category:
            return supported_category

    print("Human:\n"+user_input)
    print("AI:\n"+category)

    return 'none'
