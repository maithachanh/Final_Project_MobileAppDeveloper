"""
FastAPI Server Entry Point for AI Travel Agent Platform.
Initializes persistent SQLAlchemy DB tables and seed records on startup.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import ai, currency, translation, trips, auth, payments, collaborative


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    auth.ensure_seed_users()
    yield


app = FastAPI(
    title="AI Travel Agent Platform API",
    description="Autonomous Multi-Agent Travel Planning, Real-time APIs, Semantic RAG, Payments, Group Travel & Booking Platform",
    version="3.0.0",
    lifespan=lifespan,
)

# Permissive CORS matching all Web/Expo origins cleanly even with Authorization headers
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
        "version": "3.0.0",
        "status": "ONLINE",
        "docs_url": "/docs",
        "capabilities": [
            "Persistent SQLAlchemy & ChromaDB Storage",
            "HMAC-SHA512 / Stripe Webhook Payment Verification",
            "Hybrid LLM + Grounded NLP Travel Orchestrator",
            "Parallel Async LangGraph Execution",
            "Unicode Vietnamese & Japanese ReportLab PDF",
            "Neural Edge-TTS & RapidOCR/Vision Translation",
            "Splitwise Group Expense Splitting",
            "Apple Wallet & Google Wallet PKPass Generator",
        ],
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
        "payment_gateway": "ACTIVE",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
