from fastapi import APIRouter, Depends, status, HTTPException, Query
import sqlite3
from typing import List

from app.database import get_db_connection
from app.models.customer import CustomerModel
from app.views import CustomerCreate, CustomerResponse

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("/", response_model=List[CustomerResponse])
def get_customers(db: sqlite3.Connection = Depends(get_db_connection)):
    return [dict(r) for r in CustomerModel.get_all(db)]

@router.get("/search", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def search_customer_by_email(
    email: str = Query(..., min_length=1, description="Email exacto del cliente a buscar"),
    db: sqlite3.Connection = Depends(get_db_connection)
):
    clean_email = email.strip()
    if not clean_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El parámetro email no puede estar vacío."
        )

    customer = CustomerModel.get_by_email(db, clean_email)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró ningún cliente con el email '{clean_email}'."
        )

    return dict(customer)

@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(data: CustomerCreate, db: sqlite3.Connection = Depends(get_db_connection)):
    c_id = CustomerModel.create(db, data.name, data.email, data.phone)
    return {**data.model_dump(), "id": c_id}

@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    try:
        deleted = CustomerModel.delete(db, customer_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        return {"detail": "Cliente eliminado"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="No se puede eliminar un cliente con una venta asociada")