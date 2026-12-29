from fastapi import FastAPI
from app.routes.auth import router as auth_router
from app.routes.wallets import router as wallet_router
from app.routes.transfers import router as transfer_router

app = FastAPI(
    title="PayCore API",
    description="A secure digital wallet and payments API",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(wallet_router)
app.include_router(transfer_router)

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