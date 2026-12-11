
from fastapi import FastAPI
from datetime import datetime, timezone

# Create FastAPI application
app = FastAPI(
    title="FinOpsFlow API",
    description="Cloud Cost Intelligence and Unit Economics Engine",
    version="1.0.0"
)


# Root endpoint
@app.get("/")
def home():
    return {
        "project": "FinOpsFlow",
        "message": "Welcome to FinOpsFlow Cloud Cost Intelligence Platform",
        "status": "Running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FinOpsFlow",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# Project information endpoint
@app.get("/api/v1/info")
def project_info():
    return {
        "project_name": "FinOpsFlow",
        "domain": "Financial Operations",
        "database": "DuckDB",
        "backend": "FastAPI",
        "version": "1.0.0"
    }
