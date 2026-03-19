from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.customer import Customer
from services.ingestion import run_ingestion

app = FastAPI(title="Data Pipeline Service")


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.post("/api/ingest")
def ingest():
    records_processed = run_ingestion()
    return {"status": "success", "records_processed": records_processed}


@app.get("/api/customers")
def list_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.query(Customer).count()
    offset = (page - 1) * limit
    customers = db.query(Customer).order_by(Customer.customer_id).offset(offset).limit(limit).all()

    return {
        "data": [_serialize(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"data": _serialize(customer)}


@app.delete("/api/customers/{customer_id}")
def delete_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(customer)
    db.commit()
    return {"status": "success", "deleted": customer_id}


@app.delete("/api/customers")
def delete_all_customers(db: Session = Depends(get_db)):
    count = db.query(Customer).delete()
    db.commit()
    return {"status": "success", "deleted_count": count}


def _serialize(c: Customer) -> dict:
    return {
        "customer_id": c.customer_id,
        "first_name": c.first_name,
        "last_name": c.last_name,
        "email": c.email,
        "phone": c.phone,
        "address": c.address,
        "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
        "account_balance": float(c.account_balance) if c.account_balance is not None else None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }
