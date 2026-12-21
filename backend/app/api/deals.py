
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Deal

router = APIRouter()


@router.post("/deals")
def create_deal(
    customer_name: str,
    company_name: str,
    deal_value: str,
    db: Session = Depends(get_db)
):
    new_deal = Deal(
        customer_name=customer_name,
        company_name=company_name,
        deal_value=deal_value
    )

    db.add(new_deal)
    db.commit()
    db.refresh(new_deal)

    return {
        "message": "Deal created successfully!",
        "deal_id": new_deal.id,
        "customer_name": new_deal.customer_name,
        "company_name": new_deal.company_name,
        "deal_value": new_deal.deal_value
    }


@router.get("/deals")
def get_deals(db: Session = Depends(get_db)):
    deals = db.query(Deal).all()

    return deals
