
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.routes import marketing
from backend.app.routes.images import router as image_router


# Define project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
TEMPLATES_DIR = FRONTEND_DIR / "templates"
STATIC_DIR = FRONTEND_DIR / "static"


app = FastAPI(
    title="MarketMind AI API",
    description="An AI-powered product marketing content generator.",
    version="1.0.0"
)


# Serve frontend static files
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

app.mount(
    "/frontend/static",
    StaticFiles(directory=STATIC_DIR),
    name="frontend-static"
)


# Register API routes
app.include_router(
    marketing.router,
    prefix="/api/v1/marketing",
    tags=["Marketing"]
)
app.include_router(image_router)


# Frontend page routes
@app.get("/", include_in_schema=False)
async def homepage():
    return FileResponse(TEMPLATES_DIR / "index.html")


@app.get("/campaign-generator", include_in_schema=False)
async def campaign_generator():
    return FileResponse(TEMPLATES_DIR / "CampaignGenerator.html")


@app.get("/campaign-results", include_in_schema=False)
async def campaign_results():
    return FileResponse(TEMPLATES_DIR / "CampaignResults.html")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
