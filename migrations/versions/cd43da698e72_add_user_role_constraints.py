
"""add user role constraints

Revision ID: cd43da698e72
Revises: 69729c952333
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "cd43da698e72"
down_revision: Union[str, Sequence[str], None] = "69729c952333"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Convert existing users to the new staff role.
    op.execute(
        "UPDATE users SET role = 'staff' WHERE role = 'user'"
    )

    # Allow only admin and staff roles.
    op.create_check_constraint(
        "ck_users_role_valid",
        "users",
        "role IN ('admin', 'staff')",
    )

    # Set the PostgreSQL default role.
    op.alter_column(
        "users",
        "role",
        existing_type=sa.String(length=100),
        existing_nullable=False,
        server_default=sa.text("'staff'"),
    )


def downgrade() -> None:
    # Remove the role constraint and database default.
    op.drop_constraint(
        "ck_users_role_valid",
        "users",
        type_="check",
    )

    op.alter_column(
        "users",
        "role",
        existing_type=sa.String(length=100),
        existing_nullable=False,
        server_default=None,
    )
