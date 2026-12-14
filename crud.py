from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

import models
from schemas import ExpenseCreate


def create_expense(db: Session, expense: ExpenseCreate):
    db_expense = models.Expense(**expense.model_dump())
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


def get_expenses(
    db: Session,
    sort=None,
    category=None,
    min_amount=None,
    date_from=None,
    date_to=None,
):
    query = db.query(models.Expense)

    if category:
        query = query.filter(models.Expense.category == category)
    if min_amount is not None:
        query = query.filter(models.Expense.amount >= min_amount)
    if date_from:
        start = datetime.combine(date_from, time.min)
        query = query.filter(models.Expense.created_at >= start)
    if date_to:
        end = datetime.combine(date_to + timedelta(days=1), time.min)
        query = query.filter(models.Expense.created_at < end)

    if sort == "asc":
        query = query.order_by(models.Expense.amount.asc())
    elif sort == "desc":
        query = query.order_by(models.Expense.amount.desc())
    else:
        query = query.order_by(models.Expense.created_at.desc())

    return query.all()


def get_expense(db: Session, expense_id: int):
    return db.query(models.Expense).filter(models.Expense.id == expense_id).first()


def edit_expense(db: Session, expense_id: int, expense: ExpenseCreate):
    db_expense = get_expense(db, expense_id)
    if db_expense is None:
        return None

    for key, value in expense.model_dump().items():
        setattr(db_expense, key, value)

    db.commit()
    db.refresh(db_expense)
    return db_expense


def delete_expense(db: Session, expense_id: int):
    db_expense = get_expense(db, expense_id)
    if db_expense is None:
        return False

    db.delete(db_expense)
    db.commit()
    return True


def get_expenses_summary(db: Session):
    total_expenses = db.query(func.count(models.Expense.id)).scalar() or 0
    total_amount = db.query(func.sum(models.Expense.amount)).scalar() or 0
    average_amount = db.query(func.avg(models.Expense.amount)).scalar() or 0

    return {
        "total_expenses": total_expenses,
        "total_amount": round(float(total_amount), 2),
        "average_amount": float(average_amount),
    }


def get_expenses_by_category(db: Session):
    rows = (
        db.query(models.Expense.category, func.sum(models.Expense.amount))
        .group_by(models.Expense.category)
        .order_by(func.sum(models.Expense.amount).desc())
        .all()
    )
    return [
        {"category": category, "total_amount": round(float(total or 0), 2)}
        for category, total in rows
    ]


def get_expenses_count_by_category(db: Session):
    rows = (
        db.query(models.Expense.category, func.count(models.Expense.id))
        .group_by(models.Expense.category)
        .all()
    )
    return {category: count for category, count in rows}


def get_highest_expense_by_category(db: Session):
    rows = (
        db.query(models.Expense.category, func.max(models.Expense.amount))
        .group_by(models.Expense.category)
        .all()
    )
    return {category: amount for category, amount in rows}
