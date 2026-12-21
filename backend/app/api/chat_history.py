from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database.db import get_db
from app.database.models import AIChatHistory

router = APIRouter(
    prefix="/api/history/chat",
    tags=["AI Chat History"]
)


class ChatHistoryCreate(BaseModel):
    question: str
    answer: str
    deal_id: Optional[int] = None
    customer_name: Optional[str] = None


# SAVE AI CHAT HISTORY
@router.post("/")
def save_chat_history(
    data: ChatHistoryCreate,
    db: Session = Depends(get_db)
):
    history = AIChatHistory(**data.model_dump())

    db.add(history)
    db.commit()
    db.refresh(history)

    return {
        "message": "AI chat history saved successfully",
        "history": {
            "id": history.id,
            "deal_id": history.deal_id,
            "customer_name": history.customer_name,
            "question": history.question,
            "answer": history.answer,
            "created_at": history.created_at
        }
    }


# GET AI CHAT HISTORY
@router.get("/")
def get_chat_history(
    deal_id: Optional[int] = None,
    customer_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(AIChatHistory)

    if deal_id is not None:
        query = query.filter(
            AIChatHistory.deal_id == deal_id
        )

    if customer_name:
        query = query.filter(
            AIChatHistory.customer_name.ilike(
                f"%{customer_name}%"
            )
        )

    return query.order_by(
        AIChatHistory.created_at.desc()
    ).all()


# DELETE AI CHAT HISTORY
@router.delete("/{history_id}")
def delete_chat_history(
    history_id: int,
    db: Session = Depends(get_db)
):
    history = db.query(AIChatHistory).filter(
        AIChatHistory.id == history_id
    ).first()

    if not history:
        raise HTTPException(
            status_code=404,
            detail="Chat history not found"
        )

    db.delete(history)
    db.commit()

    return {
        "message": "AI chat history deleted successfully"
    }