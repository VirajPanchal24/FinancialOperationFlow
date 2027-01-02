
from fastapi import FastAPI

from backend.api.routes.analytics import router as analytics_router


# Create FastAPI application
app = FastAPI(
    title="FinOpsFlow API",
    description="Cloud Cost Intelligence & Unit Economics Engine",
    version="1.0.0"
)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to FinOpsFlow API",
        "project": "Cloud Cost Intelligence & Unit Economics Engine",
        "status": "Running successfully"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "application": "FinOpsFlow API"
    }


# Register analytics API routes
app.include_router(
    analytics_router,
    prefix="/api/v1/analytics",
    tags=["Cloud Analytics"]
)
