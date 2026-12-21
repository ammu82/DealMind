
import json
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Deal, Interaction
from app.services.ai_service import client

router = APIRouter()


@router.get("/deals/{deal_id}/briefing")
def generate_deal_briefing(
    deal_id: int,
    db: Session = Depends(get_db)
):

    # Get deal details
    deal = db.query(Deal).filter(
        Deal.id == deal_id
    ).first()

    if not deal:
        raise HTTPException(
            status_code=404,
            detail="Deal not found"
        )

    # Get previous interactions
    interactions = (
        db.query(Interaction)
        .filter(Interaction.deal_id == deal_id)
        .order_by(Interaction.created_at.desc())
        .all()
    )

    if not interactions:
        raise HTTPException(
            status_code=404,
            detail="No interaction history found"
        )

    # Prepare customer history
    history = []

    for item in interactions:
        history.append({
            "interaction_type": item.interaction_type,
            "transcript": item.transcript,
            "objections": item.objections,
            "competitors": item.competitors,
            "stakeholder_concerns": item.stakeholder_concerns,
            "pricing_discussion": item.pricing_discussion,
            "ai_summary": item.ai_summary
        })

    prompt = f"""
You are an expert sales intelligence assistant.

Analyze the following deal history and prepare a
pre-call briefing for the sales representative.

Deal Details:
Customer: {deal.customer_name}
Company: {deal.company_name}
Deal Value: {deal.deal_value}
Deal Status: {deal.status}

Previous Interactions:
{json.dumps(history, indent=2)}

Generate these details:

1. Customer overview
2. Previous objections
3. Competitors
4. Stakeholder concerns
5. Pricing concerns
6. Deal risk level (Low, Medium, High)
7. Recommended sales strategy
8. Questions to ask in the next call
9. Next action plan

Return ONLY valid JSON with these exact keys:
customer_overview,
previous_objections,
competitors,
stakeholder_concerns,
pricing_concerns,
risk_level,
recommended_strategy,
next_call_questions,
next_action_plan

Use only the supplied deal history.
Do not invent missing information.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        result = response.choices[0].message.content

        if not result:
            raise ValueError("AI returned an empty response")

        result = result.strip()
        result = re.sub(r"^```(?:json)?\s*", "", result)
        result = re.sub(r"\s*```$", "", result)

        start = result.find("{")
        end = result.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("AI did not return valid JSON")

        briefing = json.loads(result[start:end + 1])

        return {
            "message": "AI Pre-Call Briefing generated successfully!",
            "deal_id": deal.id,
            "customer_name": deal.customer_name,
            "company_name": deal.company_name,
            "total_interactions": len(interactions),
            "briefing": briefing
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Briefing generation failed: {str(e)}"
        )
