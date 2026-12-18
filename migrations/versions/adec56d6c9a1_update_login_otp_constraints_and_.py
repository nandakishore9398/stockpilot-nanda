"""update login otp constraints and timezone

Revision ID: adec56d6c9a1
Revises: cd43da698e72
Create Date: 2026-12-18 16:37:45.093252

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'adec56d6c9a1'
down_revision: Union[str, Sequence[str], None] = 'cd43da698e72'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None




def upgrade() -> None:
    op.alter_column(
        "login_otps",
        "expires_at",
        existing_type=postgresql.TIMESTAMP(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=False,
        postgresql_using="expires_at AT TIME ZONE 'UTC'",
    )

    op.create_index(
        "ix_login_otps_user_id",
        "login_otps",
        ["user_id"],
        unique=False,
    )

    op.create_check_constraint(
        "ck_login_otps_attempts_nonnegative",
        "login_otps",
        "attempts >= 0",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_login_otps_attempts_nonnegative",
        "login_otps",
        type_="check",
    )

    op.drop_index(
        "ix_login_otps_user_id",
        table_name="login_otps",
    )

    op.alter_column(
        "login_otps",
        "expires_at",
        existing_type=sa.DateTime(timezone=True),
        type_=postgresql.TIMESTAMP(),
        existing_nullable=False,
        postgresql_using="expires_at AT TIME ZONE 'UTC'",
    )
