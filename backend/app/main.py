
from fastapi import FastAPI

app = FastAPI(
    title="Welfare Scheme Platform",
    description="AI-powered government welfare scheme platform",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welfare Scheme API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
