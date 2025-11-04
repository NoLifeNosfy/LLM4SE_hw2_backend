import base64
import json

import requests
from fastapi import APIRouter, UploadFile, File

from app.core.config import settings

router = APIRouter()

@router.post("/vop", response_model=str)
async def vop(file: UploadFile = File(...)):
    audio_bytes = await file.read()
    speech_base64 = base64.b64encode(audio_bytes).decode("utf-8")

    payload = {
        "format": "wav",
        "rate": 16000,
        "channel": 1,
        "cuid": "Hambridge",
        "token": get_access_token(),
        "len": len(audio_bytes),
        "speech": speech_base64
    }

    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }

    response = requests.post("https://vop.baidu.com/server_api", json=payload, headers=headers)
    result = response.json()
    print(result)
    if result.get('err_no') != 0:
        raise Exception(result.get('err_msg'))

    strings = result.get("result")
    return " ".join(strings)


def get_access_token():
    """
    使用 AK，SK 生成鉴权签名（Access Token）
    :return: access_token，或是None(如果错误)
    """
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {"grant_type": "client_credentials", "client_id": settings.BAIDU_VOP_AK, "client_secret": settings.BAIDU_VOP_SECRET}
    return str(requests.post(url, params=params).json().get("access_token"))