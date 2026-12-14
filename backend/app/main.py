from fastapi import FastAPI 

app = FastAPI (
    title="StockPilot API",
    description="Backend API for StockPilot Inventory Management System",
    version="1.0.0"
) 

@app.get("/")
async def intro():
    return {"message":"Welcome to StockPilot"}

@app.get("/health" , tags = ["Health"])
async def health_check():
    return {"status" : "ok"} 