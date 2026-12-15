"""Add persisted investigation findings and calculation records."""
from alembic import op
from app.core.db import Base
from app.domain import models  # noqa: F401

revision = "0003_investigation_records"
down_revision = "0002_auth_password"
branch_labels = None
depends_on = None


def upgrade() -> None:
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    for table in ("impact_calculations", "investigation_findings"):
        op.drop_table(table)
