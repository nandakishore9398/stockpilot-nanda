
from fastapi import FastAPI
from backend.app.routers import auth

from backend.app.routers import product

app = FastAPI(
    title="StockPilot API",
    description="Backend API for StockPilot Inventory Management System",
    version="1.0.0"
)

@app.get("/")
async def intro():
    return {"message": "Welcome to StockPilot"}


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}


# Register Product Router
app.include_router(product.router)
app.include_router(auth.router)
