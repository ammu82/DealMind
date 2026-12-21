

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database.db import get_db
from app.database.models import (
    Interaction,
    Deal,
    CustomerHistory
)
from app.services.ai_service import extract_deal_insights

router = APIRouter()


class TranscriptRequest(BaseModel):
    transcript: str


# SAVE INTERACTION + CUSTOMER HISTORY
@router.post("/deals/{deal_id}/interactions")
def create_interaction(
    deal_id: int,
    interaction_type: str,
    transcript: str,
    objections: str = "",
    competitors: str = "",
    stakeholder_concerns: str = "",
    pricing_discussion: str = "",
    ai_summary: str = "",
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(
        Deal.id == deal_id
    ).first()

    if not deal:
        raise HTTPException(
            status_code=404,
            detail="Deal not found"
        )

    try:
        new_interaction = Interaction(
            deal_id=deal_id,
            interaction_type=interaction_type,
            transcript=transcript,
            objections=objections,
            competitors=competitors,
            stakeholder_concerns=stakeholder_concerns,
            pricing_discussion=pricing_discussion,
            ai_summary=ai_summary
        )

        db.add(new_interaction)

        history = CustomerHistory(
            deal_id=deal_id,
            customer_name=deal.customer_name,
            action="Interaction Added",
            description=f"New {interaction_type} interaction saved."
        )

        db.add(history)
        db.commit()
        db.refresh(new_interaction)

        return {
            "message": "Interaction and customer history saved successfully!",
            "interaction_id": new_interaction.id,
            "deal_id": deal_id,
            "customer_name": deal.customer_name
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save interaction: {str(e)}"
        )


# GET ALL INTERACTIONS
@router.get("/deals/{deal_id}/interactions")
def get_interactions(
    deal_id: int,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(
        Deal.id == deal_id
    ).first()

    if not deal:
        raise HTTPException(
            status_code=404,
            detail="Deal not found"
        )

    return (
        db.query(Interaction)
        .filter(Interaction.deal_id == deal_id)
        .order_by(Interaction.created_at.desc())
        .all()
    )


# AI SALES CALL ANALYSIS + CUSTOMER HISTORY
@router.post("/deals/{deal_id}/analyze")
def analyze_deal(
    deal_id: int,
    request: TranscriptRequest,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(
        Deal.id == deal_id
    ).first()

    if not deal:
        raise HTTPException(
            status_code=404,
            detail="Deal not found"
        )

    try:
        insights = extract_deal_insights(
            request.transcript
        )

        new_interaction = Interaction(
            deal_id=deal_id,
            interaction_type="AI Analyzed Sales Call",
            transcript=request.transcript,
            objections=str(insights.get("objections", "")),
            competitors=str(insights.get("competitors", "")),
            stakeholder_concerns=str(
                insights.get("stakeholder_concerns", "")
            ),
            pricing_discussion=str(
                insights.get("pricing_discussion", "")
            ),
            ai_summary=str(
                insights.get("ai_summary", "")
            )
        )

        db.add(new_interaction)

        history = CustomerHistory(
            deal_id=deal_id,
            customer_name=deal.customer_name,
            action="AI Sales Call Analysis",
            description="Sales call transcript analyzed successfully by AI."
        )

        db.add(history)
        db.commit()
        db.refresh(new_interaction)

        return {
            "message": "Deal analyzed and customer history saved!",
            "deal_id": deal_id,
            "interaction_id": new_interaction.id,
            "customer_name": deal.customer_name,
            "insights": insights
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {str(e)}"
        )


