"""Keep report evidence photos in Postgres so they survive redeploys.

Revision ID: 003_report_photo_blob
Revises: 002_user_password_hash
Create Date: 2026-12-03 06:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "003_report_photo_blob"
down_revision: Union[str, None] = "002_user_password_hash"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("reports")}
    if "photo_blob" not in columns:
        op.add_column("reports", sa.Column("photo_blob", sa.LargeBinary(), nullable=True))
    if "photo_mime" not in columns:
        op.add_column("reports", sa.Column("photo_mime", sa.String(length=64), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("reports")}
    if "photo_mime" in columns:
        op.drop_column("reports", "photo_mime")
    if "photo_blob" in columns:
        op.drop_column("reports", "photo_blob")
