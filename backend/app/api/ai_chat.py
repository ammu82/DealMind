
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Deal, AIChatHistory
from app.services.ai_service import client

router = APIRouter(
    prefix="/api/ai-chat",
    tags=["AI Chat"]
)


class ChatRequest(BaseModel):
    question: str
    deal_id: int | None = None


@router.post("/")
def ask_ai(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    deal = None

    if request.deal_id is not None:
        deal = db.query(Deal).filter(
            Deal.id == request.deal_id
        ).first()

        if not deal:
            raise HTTPException(
                status_code=404,
                detail="Deal not found"
            )

    prompt = f"""
You are an expert Sales Deal Intelligence Assistant.

Answer the user's question clearly and accurately.
Do not invent deal information.

Question:
{request.question}
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        answer = response.choices[0].message.content

        if not answer:
            raise ValueError("AI returned an empty response")

        history = AIChatHistory(
            deal_id=deal.id if deal else None,
            customer_name=deal.customer_name if deal else None,
            question=request.question,
            answer=answer
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return {
            "message": "AI response generated and chat history saved!",
            "chat_id": history.id,
            "deal_id": history.deal_id,
            "customer_name": history.customer_name,
            "question": history.question,
            "answer": history.answer
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"AI chat failed: {str(e)}"
        )


@router.get("/history")
def get_ai_chat_history(
    deal_id: int | None = None,
    customer_name: str | None = None,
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

    records = query.order_by(
        AIChatHistory.created_at.desc()
    ).all()

    return {
        "total_chats": len(records),
        "history": [
            {
                "chat_id": item.id,
                "deal_id": item.deal_id,
                "customer_name": item.customer_name,
                "question": item.question,
                "answer": item.answer,
                "created_at": (
                    item.created_at.isoformat()
                    if item.created_at else None
                )
            }
            for item in records
        ]
    }
