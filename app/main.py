from fastapi import FastAPI
from app.api.routes.auth import router as auth_router
from app.api.routes.trip import router as trip_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="FastAPI + Supabase Auth Demo")

# 可选：处理跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 或指定你的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由


app.include_router(auth_router, prefix="/auth", tags=["auth"])
from app.api.routes.event import router as event_router
from app.api.routes.location import router as location_router
from app.api.routes.route import router as route_router
from app.api.routes.map import router as map_router
from app.api.routes.vop import router as vop_router
from app.api.routes import agent

app.include_router(trip_router, prefix="/api", tags=["trips"])
app.include_router(agent.router, prefix="/api", tags=["agent"])
from app.api.routes.budget import router as budget_router
app.include_router(budget_router, prefix="/api", tags=["budget"])
app.include_router(event_router, prefix="/api", tags=["events"])
app.include_router(location_router, prefix="/api", tags=["locations"])
app.include_router(route_router, prefix="/api", tags=["routes"])

app.include_router(map_router, prefix="/api", tags=["map"])

app.include_router(vop_router, prefix="/api", tags=["vop"])


@app.get("/")
async def root():
    return {"message": "Hello hajimi!"}
