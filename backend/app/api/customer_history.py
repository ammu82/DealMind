
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database.db import get_db
from app.database.models import CustomerHistory, Deal

router = APIRouter(
    prefix="/api/history/customer",
    tags=["Customer History"]
)


class CustomerHistoryCreate(BaseModel):
    deal_id: int
    customer_name: str
    action: str
    description: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None


# SAVE CUSTOMER HISTORY
@router.post("/")
def create_customer_history(
    data: CustomerHistoryCreate,
    db: Session = Depends(get_db)
):
    deal = db.query(Deal).filter(
        Deal.id == data.deal_id
    ).first()

    if not deal:
        raise HTTPException(
            status_code=404,
            detail="Deal not found"
        )

    history = CustomerHistory(**data.model_dump())

    db.add(history)
    db.commit()
    db.refresh(history)

    return {
        "message": "Customer history saved successfully",
        "history": {
            "id": history.id,
            "deal_id": history.deal_id,
            "customer_name": history.customer_name,
            "action": history.action,
            "description": history.description,
            "old_value": history.old_value,
            "new_value": history.new_value,
            "created_at": history.created_at
        }
    }


# GET CUSTOMER HISTORY
@router.get("/")
def get_customer_history(
    deal_id: Optional[int] = None,
    customer_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(CustomerHistory)

    if deal_id is not None:
        query = query.filter(
            CustomerHistory.deal_id == deal_id
        )

    if customer_name:
        query = query.filter(
            CustomerHistory.customer_name.ilike(
                f"%{customer_name}%"
            )
        )

    return query.order_by(
        CustomerHistory.created_at.desc()
    ).all()


# DELETE CUSTOMER HISTORY
@router.delete("/{history_id}")
def delete_customer_history(
    history_id: int,
    db: Session = Depends(get_db)
):
    history = db.query(CustomerHistory).filter(
        CustomerHistory.id == history_id
    ).first()

    if not history:
        raise HTTPException(
            status_code=404,
            detail="History not found"
        )

    db.delete(history)
    db.commit()

    return {
        "message": "Customer history deleted successfully"
    }
