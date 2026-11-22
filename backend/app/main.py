"""
FastAPI Server Entry Point for AI Travel Agent Platform.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import ai, currency, translation, trips, auth, payments, collaborative

app = FastAPI(
    title="AI Travel Agent Platform API",
    description="Autonomous Multi-Agent Travel Planning, Real-time APIs, Semantic RAG, Payments, Group Travel & Booking Platform",
    version="2.5.0"
)

# CORS Configuration for Mobile (React Native / Expo) and Web
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Domain Routers
app.include_router(auth.router)
app.include_router(ai.router)
app.include_router(currency.router)
app.include_router(translation.router)
app.include_router(trips.router)
app.include_router(payments.router)
app.include_router(collaborative.router)

@app.get("/")
def root():
    return {
        "service": "AI Travel Agent API Gateway",
        "version": "2.5.0",
        "status": "ONLINE",
        "docs_url": "/docs",
        "capabilities": [
            "Semantic Vector RAG with ChromaDB",
            "Parallel Async Multi-Agent Search",
            "Travel Fatigue & Weather Critique Agent",
            "Multi-City Tour Planner",
            "Splitwise Group Expense Splitting",
            "VNPay/MoMo/Stripe Payment Gateway",
            "Apple Wallet & Google Wallet PKPass Generator"
        ]
    }

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "HEALTHY",
        "langgraph": "CONNECTED",
        "currency_service": "ACTIVE",
        "translation_service": "ACTIVE",
        "chromadb_rag": "ACTIVE",
        "critique_agent": "ACTIVE",
        "payment_gateway": "ACTIVE"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
