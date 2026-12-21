
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.db import engine, Base
from app.database import models

from app.api.deals import router as deals_router
from app.api.interactions import router as interactions_router
from app.api.memory import router as memory_router
from app.api.intelligence import router as intelligence_router
from app.api.risk import router as risk_router
from app.api.strategy import router as strategy_router

# History APIs
from app.api.customer_history import router as customer_history_router
from app.api.chat_history import router as chat_history_router

# AI Chat API
from app.api.ai_chat import router as ai_chat_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Deal Intelligence Agent",
    description="AI-powered Sales Deal Intelligence System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://dealmind-frontend.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
    

@app.get("/")
def home():
    return {
        "message": "Deal Intelligence Agent is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Existing APIs
app.include_router(deals_router)
app.include_router(interactions_router)
app.include_router(memory_router)
app.include_router(intelligence_router)
app.include_router(risk_router)
app.include_router(strategy_router)

# History APIs
app.include_router(customer_history_router)
app.include_router(chat_history_router)

# AI Chat API
app.include_router(ai_chat_router)

