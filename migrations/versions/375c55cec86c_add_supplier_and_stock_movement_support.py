"""add supplier and stock movement support

Revision ID: 375c55cec86c
Revises: adec56d6c9a1
Create Date: 2026-12-21 14:49:25.034527
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "375c55cec86c"
down_revision: Union[str, Sequence[str], None] = "adec56d6c9a1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # Supplier columns
    op.add_column(
        "suppliers",
        sa.Column("address", sa.String(length=255), nullable=True),
    )

    op.add_column(
        "suppliers",
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    # Stock movement columns
    op.add_column(
        "stock_movements",
        sa.Column("supplier_id", sa.Integer(), nullable=True),
    )

    op.add_column(
        "stock_movements",
        sa.Column("movement_type", sa.String(length=20), nullable=True),
    )

    op.add_column(
        "stock_movements",
        sa.Column("notes", sa.String(length=500), nullable=True),
    )

    # Backfill existing movements as opening stock
    op.execute(
        """
        UPDATE stock_movements
        SET movement_type = 'IN'
        WHERE movement_type IS NULL
        """
    )

    # Enforce movement type requirements
    op.alter_column(
        "stock_movements",
        "movement_type",
        existing_type=sa.String(length=20),
        nullable=False,
    )

    op.create_check_constraint(
        "ck_stock_movements_type",
        "stock_movements",
        "movement_type IN ('IN', 'OUT', 'ADJUSTMENT')",
    )

    # Product -> Supplier: RESTRICT
    op.drop_constraint(
        "products_supplier_id_fkey",
        "products",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "fk_products_supplier_id_suppliers",
        "products",
        "suppliers",
        ["supplier_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    # Stock Movement -> Product: RESTRICT
    op.drop_constraint(
        "stock_movements_product_id_fkey",
        "stock_movements",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "fk_stock_movements_product_id_products",
        "stock_movements",
        "products",
        ["product_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    # Stock Movement -> Supplier: SET NULL
    op.create_foreign_key(
        "fk_stock_movements_supplier_id_suppliers",
        "stock_movements",
        "suppliers",
        ["supplier_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:

    # Remove new foreign keys
    op.drop_constraint(
        "fk_stock_movements_supplier_id_suppliers",
        "stock_movements",
        type_="foreignkey",
    )

    op.drop_constraint(
        "fk_stock_movements_product_id_products",
        "stock_movements",
        type_="foreignkey",
    )

    op.drop_constraint(
        "fk_products_supplier_id_suppliers",
        "products",
        type_="foreignkey",
    )

    # Restore original foreign keys
    op.create_foreign_key(
        "products_supplier_id_fkey",
        "products",
        "suppliers",
        ["supplier_id"],
        ["id"],
    )

    op.create_foreign_key(
        "stock_movements_product_id_fkey",
        "stock_movements",
        "products",
        ["product_id"],
        ["id"],
    )

    # Remove new check constraint
    op.drop_constraint(
        "ck_stock_movements_type",
        "stock_movements",
        type_="check",
    )

    # Remove new stock movement columns
    op.drop_column("stock_movements", "notes")
    op.drop_column("stock_movements", "movement_type")
    op.drop_column("stock_movements", "supplier_id")

    # Remove new supplier columns
    op.drop_column("suppliers", "created_at")
    op.drop_column("suppliers", "address")