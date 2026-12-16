"""A person can keep mentors as favourites.

Revision ID: 0007
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "favourite_mentors",
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("mentor_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["mentor_id"], ["mentor_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "mentor_id"),
    )


def downgrade() -> None:
    op.drop_table("favourite_mentors")
