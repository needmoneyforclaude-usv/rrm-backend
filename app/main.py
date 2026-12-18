import runpy
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routers import (auth_router, maintenance_router,
                             notification_router, reservation_router,
                             resource_router, statistics_router,
                             team_router, user_router)

MIGRATE_SCRIPT = Path(__file__).resolve().parent.parent / "db" / "migrate.py"
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    runpy.run_path(str(MIGRATE_SCRIPT), run_name="__main__")
    yield


app = FastAPI(title="Research Resource Manager API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR.joinpath("images").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(team_router.router)
app.include_router(resource_router.router)
app.include_router(reservation_router.router)
app.include_router(maintenance_router.router)
app.include_router(maintenance_router.periods_router)
app.include_router(notification_router.router)
app.include_router(statistics_router.router)


@app.get("/")
def root():
    return {"status": "ok"}
