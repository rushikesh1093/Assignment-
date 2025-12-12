from fastapi import FastAPI
from app.api.endpoints import router
from app.core.database import db

app = FastAPI(title="Organization Management Service")

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
async def startup_db_client():
    db.connect()

@app.on_event("shutdown")
async def shutdown_db_client():
    db.close()

app.include_router(router)

@app.get("/")
async def root():
    return FileResponse('static/index.html')
