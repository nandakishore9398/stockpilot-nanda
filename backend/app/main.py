
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routers import auth, product, user, supplier, order, stock

app = FastAPI(
    title="StockPilot API",
    description="Backend API for StockPilot Inventory Management System",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
app.include_router(user.router)
app.include_router(supplier.router)
app.include_router(order.router)
app.include_router(stock.router)
