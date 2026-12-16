"""Before the session: reminders that were sent, the preparation sheet, and a list to wait for open times.

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    for table in ("session_bookings", "office_hours"):
        op.add_column(
            table, sa.Column("reminders_sent", sa.JSON(), nullable=False, server_default="[]")
        )
    op.add_column(
        "session_bookings",
        sa.Column("preparation", sa.JSON(), nullable=False, server_default="{}"),
    )
    op.create_table(
        "waiting_entries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("mentor_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["mentor_id"], ["mentor_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("mentor_id", "user_id"),
    )
    op.create_index(op.f("ix_waiting_entries_user_id"), "waiting_entries", ["user_id"])


def downgrade() -> None:
    op.drop_table("waiting_entries")
    op.drop_column("session_bookings", "preparation")
    for table in ("office_hours", "session_bookings"):
        op.drop_column(table, "reminders_sent")
