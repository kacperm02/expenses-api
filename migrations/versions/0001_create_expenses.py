"""create expenses table

Revision ID: 0001_create_expenses
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_create_expenses"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "expenses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("category", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="check_amount_positive"),
    )
    op.create_index("ix_expenses_id", "expenses", ["id"])


def downgrade() -> None:
    op.drop_index("ix_expenses_id", table_name="expenses")
    op.drop_table("expenses")
