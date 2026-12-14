from datetime import date
from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import crud
import models
from database import SessionLocal
from schemas import ExpenseCreate, ExpenseResponse, ExpenseSummary

app = FastAPI(
    title="Expenses API",
    description="API do zarządzania wydatkami",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "Expenses API działa"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/expenses", response_model=ExpenseResponse, status_code=201)
def create_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    return crud.create_expense(db, expense)


@app.get("/expenses", response_model=list[ExpenseResponse])
def get_expenses(
    sort: Optional[Literal["asc", "desc"]] = Query(default=None),
    category: Optional[str] = Query(default=None),
    min_amount: Optional[float] = Query(default=None, ge=0),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
):
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=400, detail="date_from nie może być późniejsze niż date_to")
    return crud.get_expenses(db, sort, category, min_amount, date_from, date_to)


@app.get("/expenses/summary", response_model=ExpenseSummary)
def get_expenses_summary(db: Session = Depends(get_db)):
    return crud.get_expenses_summary(db)


@app.get("/expenses/summary/categories")
def get_expenses_by_category(db: Session = Depends(get_db)):
    return crud.get_expenses_by_category(db)


@app.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = crud.get_expense(db, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Wydatek nie został znaleziony")
    return expense


@app.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def edit_expense(expense_id: int, expense: ExpenseCreate, db: Session = Depends(get_db)):
    updated = crud.edit_expense(db, expense_id, expense)
    if updated is None:
        raise HTTPException(status_code=404, detail="Wydatek nie został znaleziony")
    return updated


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_expense(db, expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Wydatek nie został znaleziony")
    return Response(status_code=204)
