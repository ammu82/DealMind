
import json
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Deal, Interaction
from app.services.ai_service import client

router = APIRouter()


@router.get("/deals/{deal_id}/strategy")
def recommend_winning_strategy(
    deal_id: int,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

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
You are an expert sales strategy advisor.

Analyze this deal and recommend a winning sales strategy.

Deal Details:
Customer: {deal.customer_name}
Company: {deal.company_name}
Deal Value: {deal.deal_value}
Deal Status: {deal.status}

Past Interaction History:
{json.dumps(history, indent=2)}

Provide:
1. Customer buying interests
2. Main customer objections
3. Competitor comparison strategy
4. Pricing negotiation strategy
5. Stakeholder engagement strategy
6. Recommended winning approach
7. Action plan for the next meeting
8. Important questions to ask the customer
9. Follow-up recommendations

Return ONLY valid JSON with these exact keys:
customer_interests, customer_objections,
competitor_strategy, pricing_strategy,
stakeholder_strategy, winning_approach,
next_meeting_action_plan, questions_to_ask,
follow_up_recommendations

Use only the supplied deal information.
Do not invent facts.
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
            raise ValueError("Invalid JSON response from AI")

        strategy = json.loads(result[start:end + 1])

        return {
            "message": "Winning Sales Strategy Generated Successfully!",
            "deal_id": deal.id,
            "customer_name": deal.customer_name,
            "company_name": deal.company_name,
            "total_interactions": len(interactions),
            "winning_strategy": strategy
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Strategy generation failed: {str(e)}"
        )
