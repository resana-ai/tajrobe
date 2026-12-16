"""A short lease for a speech job keeps long inference outside database transactions."""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "question_threads",
        sa.Column("transcript_lease_until", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("question_threads", "transcript_lease_until")
