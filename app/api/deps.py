from fastapi import HTTPException, Request
from app.core.supabase_client import get_user, refresh_session

def get_current_user(request: Request) :
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    
    token = auth_header.split(" ")[1]  # Bearer <token>
    user = get_user(token)
    if not user.user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user.user

def refresh_token(refresh_token: str):
    response = refresh_session(refresh_token)
    if response.session:
        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid refresh token")