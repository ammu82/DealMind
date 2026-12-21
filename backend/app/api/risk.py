
import json
import re

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Deal, Interaction, DealRisk
from app.services.ai_service import client

router = APIRouter()


@router.get("/deals/{deal_id}/risk")
def predict_deal_risk(
    deal_id: int,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(
        Deal.id == deal_id
    ).first()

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

    history = [
        {
            "transcript": item.transcript,
            "objections": item.objections,
            "competitors": item.competitors,
            "stakeholder_concerns": item.stakeholder_concerns,
            "pricing_discussion": item.pricing_discussion,
            "ai_summary": item.ai_summary
        }
        for item in interactions
    ]

    prompt = f"""
You are an expert sales deal risk analyst.

Analyze this deal using only the supplied information.

Deal:
Customer: {deal.customer_name}
Company: {deal.company_name}
Deal Value: {deal.deal_value}
Current Status: {deal.status}

Interaction History:
{json.dumps(history, indent=2)}

Evaluate:
1. Risk level: Low, Medium or High
2. Main reasons for deal risk
3. Customer objections
4. Competitor threats
5. Stakeholder risks
6. Pricing risks
7. Recommended risk reduction strategy
8. Next best actions
9. Missing information

Return ONLY valid JSON using these exact keys:
risk_level,
risk_reasons,
customer_objections,
competitor_threats,
stakeholder_risks,
pricing_risks,
risk_reduction_strategy,
next_best_actions,
missing_information

Do not invent facts or numerical success probabilities.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}],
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

        risk_data = json.loads(result[start:end + 1])

        risk_level = str(
            risk_data.get("risk_level", "Unknown")
        ).capitalize()

        if risk_level not in ["Low", "Medium", "High"]:
            risk_level = "Unknown"

        saved_risk = db.query(DealRisk).filter(
            DealRisk.deal_id == deal_id
        ).first()

        if saved_risk:
            saved_risk.risk_level = risk_level
            saved_risk.risk_analysis = json.dumps(risk_data)
            saved_risk.updated_at = datetime.utcnow()
        else:
            saved_risk = DealRisk(
                deal_id=deal_id,
                risk_level=risk_level,
                risk_analysis=json.dumps(risk_data)
            )
            db.add(saved_risk)

        db.commit()
        db.refresh(saved_risk)

        return {
            "message": "Deal Risk Analysis Completed and Saved Successfully!",
            "deal_id": deal.id,
            "customer_name": deal.customer_name,
            "company_name": deal.company_name,
            "total_interactions": len(interactions),
            "risk_saved": True,
            "risk_analysis": risk_data
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Deal risk analysis failed: {str(e)}"
        )


@router.get("/deals/{deal_id}/saved-risk")
def get_saved_deal_risk(
    deal_id: int,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(
        Deal.id == deal_id
    ).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    saved_risk = db.query(DealRisk).filter(
        DealRisk.deal_id == deal_id
    ).first()

    if not saved_risk:
        raise HTTPException(
            status_code=404,
            detail="No saved risk analysis found"
        )

    return {
        "deal_id": deal.id,
        "customer_name": deal.customer_name,
        "company_name": deal.company_name,
        "risk_level": saved_risk.risk_level,
        "updated_at": saved_risk.updated_at,
        "risk_analysis": json.loads(saved_risk.risk_analysis)
    }
