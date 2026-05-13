from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import init_db
from app.routers import inspectors, inspections, reports, templates, photos

app = FastAPI(title="验货报告自动生成系统", version="1.0.0")

init_db()

app.include_router(inspectors.router)
app.include_router(inspections.router)
app.include_router(reports.router)
app.include_router(templates.router)
app.include_router(photos.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")
