
from app.database.db import SessionLocal
from app.database.models import Deal

def add_customers():
    db = SessionLocal()

    customers = [
        {"customer_name": "Rahul", "company_name": "Tech Solutions", "deal_value": "500000", "status": "Open"},
        {"customer_name": "Priya", "company_name": "Infosys", "deal_value": "750000", "status": "Open"},
        {"customer_name": "Suresh", "company_name": "Wipro", "deal_value": "600000", "status": "Won"},
        {"customer_name": "Anjali", "company_name": "TCS", "deal_value": "900000", "status": "Open"},
        {"customer_name": "Kiran", "company_name": "Microsoft", "deal_value": "1000000", "status": "Won"},
    ]

    try:
        for customer in customers:
            existing = db.query(Deal).filter(
                Deal.customer_name == customer["customer_name"],
                Deal.company_name == customer["company_name"]
            ).first()

            if not existing:
                db.add(Deal(**customer))

        db.commit()
        print("Customers added successfully!")

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    add_customers()
