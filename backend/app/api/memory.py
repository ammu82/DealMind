
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Deal, Interaction

router = APIRouter()


@router.get("/deals/{deal_id}/memory")
def get_deal_memory(
    deal_id: int,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()

    if not deal:
        raise HTTPException(
            status_code=404,
            detail="Deal not found"
        )

    interactions = (
        db.query(Interaction)
        .filter(Interaction.deal_id == deal_id)
        .order_by(Interaction.created_at.desc())
        .all()
    )

    return {
        "deal_id": deal.id,
        "customer_name": deal.customer_name,
        "company_name": deal.company_name,
        "deal_value": deal.deal_value,
        "status": deal.status,
        "total_interactions": len(interactions),
        "memory": [
            {
                "interaction_id": item.id,
                "interaction_type": item.interaction_type,
                "transcript": item.transcript,
                "objections": item.objections,
                "competitors": item.competitors,
                "stakeholder_concerns": item.stakeholder_concerns,
                "pricing_discussion": item.pricing_discussion,
                "ai_summary": item.ai_summary,
                "created_at": item.created_at.isoformat()
                if item.created_at else None
            }
            for item in interactions
        ]
    }
