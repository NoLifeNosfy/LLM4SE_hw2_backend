  
from openai import OpenAI

from app.core.config import settings

client = OpenAI(
    api_key=settings.QWEN_API_KEY,
    base_url='https://dashscope.aliyuncs.com/compatible-mode/v1'
)

conversation = [
    {"role": "system", "content": "你是一个乐于助人的中文AI助手。"}
]

MAX_HISTORY = 10


def chat_with_memory(user_input):
    global conversation
    # 追加用户消息
    conversation.append({"role": "user", "content": user_input})
    conversation = conversation[-MAX_HISTORY:]


    # 调用模型（你可以替换成 "gpt-4o-mini"、"qwen3-max" 等）
    response = client.chat.completions.create(
        model="qwen3-max",
        messages=conversation,
        max_tokens=800
    )

    # 提取回复内容
    reply = response.choices[0].message.content

    # 把助手回复也加入上下文，形成“记忆”
    conversation.append({"role": "assistant", "content": reply})

    return reply