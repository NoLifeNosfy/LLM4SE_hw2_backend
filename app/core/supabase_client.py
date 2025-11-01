from app.core.config import settings
from supabase import create_client, Client
from typing import Type, Optional, Any
from pydantic import BaseModel
import inflection

url: str = settings.SUPABASE_URL
key: str = settings.SUPABASE_KEY
supabase: Client = create_client(url, key)

def get_table_name(model: Type[BaseModel]) -> str:
    """根据模型名推断表名，简单转换成小写+复数"""
    name = model.__name__.replace("Model", "").lower()
    return f"{inflection.underscore(name)}s"


def fetch_objects(model: Type[BaseModel], filters: Optional[dict] = None, order_by: Optional[dict] = None) -> list[BaseModel]:
    """
    从 Supabase 查询数据，并自动转换为对应的 Pydantic 模型
    """
    table_name = get_table_name(model)
    query = supabase.table(table_name).select("*")

    # 应用查询条件
    if filters:
        for key, value in filters.items():
            query = query.eq(key, value)

    if order_by:
        for key, value in order_by.items():
            query = query.order(key, desc=(value == "desc"))

    response = query.execute()

    if not response.data:
        return []

    # 自动解析为 Pydantic 对象
    return [model(**item) for item in response.data]

def upsert_object(obj: BaseModel) -> Any:
    """
    如果记录存在则更新，否则插入新的记录
    """
    table_name = get_table_name(type(obj))
    data = obj.model_dump(mode='json')

    response = supabase.table(table_name).upsert(data).execute()


    return response.data

def delete_object(model: Type[BaseModel], obj_id: Any) -> Any:
    """
    删除指定 ID 的记录
    """
    table_name = get_table_name(model)

    response = supabase.table(table_name).delete().eq("id", obj_id).execute()

    return response

def sign_up(email: str, password: str) -> Any:
    """
    使用 Supabase 进行用户注册
    """
    response = supabase.auth.sign_up({
        "email": email,
        "password": password
    })
    return response


def sign_in(email: str, password: str) -> Any:
    """
    使用 Supabase 进行用户登录
    """
    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })
    return response

def get_user(token):
    response = supabase.auth.get_user(token)
    return response

def refresh_session(refresh_token):
    response = supabase.auth.refresh_session(refresh_token)
    return response