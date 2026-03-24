from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import signals, portfolio, stocks, backtest

app = FastAPI(
    title="低波红利策略 API",
    description="Low Volatility Dividend Strategy API",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(signals.router, prefix="/api/v1")
app.include_router(portfolio.router, prefix="/api/v1")
app.include_router(stocks.router, prefix="/api/v1")
app.include_router(backtest.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "低波红利策略 API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
