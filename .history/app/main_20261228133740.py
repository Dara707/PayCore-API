from fastapi import FastAPI

app = FastAPI(
    title="PayCore API",
    description="A secure digital wallet and payments API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to PayCore API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }