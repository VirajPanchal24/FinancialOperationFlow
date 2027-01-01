
from fastapi import FastAPI

# Create FastAPI application
app = FastAPI(
    title="FinOpsFlow API",
    description="Cloud Cost Intelligence & Unit Economics Engine",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to FinOpsFlow API",
        "project": "Cloud Cost Intelligence & Unit Economics Engine",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "application": "FinOpsFlow API"
    }
