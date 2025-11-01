from fastapi import APIRouter, HTTPException, Depends
from app.models.user import UserCreate, User
from app.core.supabase_client import sign_up, sign_in,upsert_object
from app.api.deps import get_current_user


router = APIRouter()

@router.post("/register")
def register_user(user_create: UserCreate):
    try:
        response = sign_up(str(user_create.email), user_create.password)
        user = User(
            id=response.user.id,    
            email=response.user.email,
            preferences=None
        )
        upsert_object(user)
        return {"message": "User registered successfully", "user_id": response.user.id}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login")
def login_user(user_create: UserCreate):
    try:
        response = sign_in(str(user_create.email), user_create.password)
        if response.session:
            return {
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token,
                "user": response.user.email
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
@router.get("/profile")
def profile(user=Depends(get_current_user)):
    return {"email": user.email, "id": user.id}