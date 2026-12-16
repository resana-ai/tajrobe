"""Core integration: payments, seats, safety, data requests and one meeting link.

Rows are carried over: disputes are renamed, meeting links and payout references keep their values, and
people registered for a group session get a seat each. The old audio links pointed at a demo host.

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "deletion_requests",
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("dsr_id", sa.String(length=64), nullable=True),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "processed_events",
        sa.Column("id", sa.String(length=120), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "refund_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("ref_type", sa.String(length=30), nullable=False),
        sa.Column("ref_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("org_id", sa.String(length=64), nullable=True),
        sa.Column("payment_id", sa.String(length=64), nullable=False),
        sa.Column("amount_toman", sa.Integer(), nullable=False),
        sa.Column("goodwill_toman", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("transfer_ref", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_refund_records_ref_id"), "refund_records", ["ref_id"], unique=False)
    op.create_index(op.f("ix_refund_records_status"), "refund_records", ["status"], unique=False)
    op.create_index(op.f("ix_refund_records_user_id"), "refund_records", ["user_id"], unique=False)
    op.create_table(
        "uploads",
        sa.Column("file_id", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("file_name", sa.String(length=200), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("file_id"),
    )
    op.create_index(op.f("ix_uploads_user_id"), "uploads", ["user_id"], unique=False)
    op.create_table(
        "user_blocks",
        sa.Column("blocker_id", sa.String(length=64), nullable=False),
        sa.Column("blocked_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("blocker_id", "blocked_id"),
    )
    op.create_table(
        "work_email_codes",
        sa.Column("mentor_id", sa.Uuid(), nullable=False),
        sa.Column("email_hash", sa.String(length=64), nullable=False),
        sa.Column("code_hash", sa.String(length=64), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["mentor_id"], ["mentor_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("mentor_id"),
    )
    op.create_table(
        "office_hour_seats",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("office_hour_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=25), nullable=False),
        sa.Column("price_toman", sa.Integer(), nullable=False),
        sa.Column("org_id", sa.String(length=64), nullable=True),
        sa.Column("payment_id", sa.String(length=64), nullable=True),
        sa.Column("payment_url", sa.String(length=1000), nullable=True),
        sa.Column("payment_due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("settled_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["office_hour_id"], ["office_hours.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("office_hour_id", "user_id"),
    )
    op.create_index(
        op.f("ix_office_hour_seats_office_hour_id"),
        "office_hour_seats",
        ["office_hour_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_office_hour_seats_payment_id"), "office_hour_seats", ["payment_id"], unique=True
    )
    op.create_index(
        op.f("ix_office_hour_seats_user_id"), "office_hour_seats", ["user_id"], unique=False
    )
    # disputes keeps its rows under its real name
    op.rename_table("disputes", "dispute_records")
    op.alter_column("dispute_records", "reporter_user_id", new_column_name="initiator_id")
    op.alter_column(
        "dispute_records", "reason_code", new_column_name="reason", type_=sa.String(100)
    )
    op.alter_column("dispute_records", "statement", new_column_name="details")
    op.alter_column("dispute_records", "status", type_=sa.String(30), server_default=None)
    op.execute("UPDATE dispute_records SET status = 'pending_review' WHERE status = 'open'")
    op.execute("ALTER INDEX ix_disputes_booking_id RENAME TO ix_dispute_records_booking_id")
    op.create_index("ix_dispute_records_initiator_id", "dispute_records", ["initiator_id"])
    op.create_index("ix_dispute_records_status", "dispute_records", ["status"])
    op.create_table(
        "safety_reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("reporter_id", sa.String(length=64), nullable=False),
        sa.Column("reported_user_id", sa.String(length=64), nullable=False),
        sa.Column("booking_id", sa.Uuid(), nullable=True),
        sa.Column("reason", sa.String(length=100), nullable=False),
        sa.Column("details", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("resolution_notes", sa.Text(), nullable=True),
        sa.Column("resolved_by", sa.String(length=64), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["booking_id"], ["session_bookings.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_safety_reports_reported_user_id"),
        "safety_reports",
        ["reported_user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_safety_reports_reporter_id"), "safety_reports", ["reporter_id"], unique=False
    )
    op.create_index(op.f("ix_safety_reports_status"), "safety_reports", ["status"], unique=False)
    op.create_index(
        op.f("ix_attendance_records_user_id"), "attendance_records", ["user_id"], unique=False
    )
    op.create_index(
        op.f("ix_availability_exceptions_exception_date"),
        "availability_exceptions",
        ["exception_date"],
        unique=False,
    )
    op.drop_constraint(op.f("ledger_entries_idempotency_key_key"), "ledger_entries", type_="unique")
    op.create_index(
        op.f("ix_ledger_entries_idempotency_key"),
        "ledger_entries",
        ["idempotency_key"],
        unique=True,
    )
    op.add_column("mentor_profiles", sa.Column("meeting_url", sa.String(length=500), nullable=True))
    op.add_column(
        "mentor_profiles",
        sa.Column("cancelled_sessions", sa.Integer(), nullable=False, server_default="0"),
    )
    op.drop_constraint(op.f("mentor_profiles_user_id_key"), "mentor_profiles", type_="unique")
    op.drop_index(op.f("ix_mentor_profiles_user_id"), table_name="mentor_profiles")
    op.create_index(op.f("ix_mentor_profiles_user_id"), "mentor_profiles", ["user_id"], unique=True)
    op.alter_column(
        "office_hours", "meeting_url_primary", new_column_name="meeting_url", nullable=True
    )
    op.add_column(
        "office_hours",
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.alter_column(
        "office_hours",
        "topic",
        existing_type=sa.VARCHAR(length=200),
        type_=sa.String(length=255),
        existing_nullable=False,
    )
    op.alter_column(
        "office_hours",
        "status",
        existing_type=sa.VARCHAR(length=20),
        type_=sa.String(length=25),
        existing_nullable=False,
        existing_server_default=sa.text("'scheduled'::character varying"),
    )
    op.create_index(
        op.f("ix_office_hours_start_time_utc"), "office_hours", ["start_time_utc"], unique=False
    )
    op.drop_constraint(op.f("office_hours_mentor_id_fkey"), "office_hours", type_="foreignkey")
    op.create_foreign_key(None, "office_hours", "mentor_profiles", ["mentor_id"], ["id"])
    op.execute(
        """
        INSERT INTO office_hour_seats (id, office_hour_id, user_id, status, price_toman, created_at)
        SELECT gen_random_uuid(), o.id, u.user_id, 'registered', 0, now()
        FROM office_hours o CROSS JOIN LATERAL (
            SELECT DISTINCT left(value, 64) AS user_id
            FROM json_array_elements_text(o.registered_mentee_ids)
        ) u
        """
    )
    op.drop_column("office_hours", "registered_mentee_ids")
    op.drop_column("office_hours", "meeting_url_fallback")
    op.create_index(
        op.f("ix_outbox_events_event_type"), "outbox_events", ["event_type"], unique=False
    )
    op.add_column(
        "payout_records",
        sa.Column("ref_type", sa.String(length=30), nullable=False, server_default="booking"),
    )
    op.alter_column("payout_records", "booking_id", new_column_name="ref_id")
    op.add_column("payout_records", sa.Column("transfer_ref", sa.String(length=100), nullable=True))
    op.alter_column(
        "payout_records", "sheba_number", existing_type=sa.VARCHAR(length=34), nullable=True
    )
    op.drop_index(op.f("ix_payout_records_booking_id"), table_name="payout_records")
    op.create_index(op.f("ix_payout_records_ref_id"), "payout_records", ["ref_id"], unique=True)
    op.drop_constraint(op.f("payout_records_booking_id_fkey"), "payout_records", type_="foreignkey")
    op.add_column(
        "question_threads", sa.Column("mentee_name", sa.String(length=200), nullable=True)
    )
    op.add_column(
        "question_threads", sa.Column("question_audio_file_id", sa.String(length=64), nullable=True)
    )
    op.add_column("question_threads", sa.Column("question_transcript", sa.Text(), nullable=True))
    op.add_column(
        "question_threads",
        sa.Column("transcript_tries", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("question_threads", sa.Column("org_id", sa.String(length=64), nullable=True))
    op.add_column("question_threads", sa.Column("payment_id", sa.String(length=64), nullable=True))
    op.add_column(
        "question_threads", sa.Column("payment_url", sa.String(length=1000), nullable=True)
    )
    op.add_column(
        "question_threads", sa.Column("payment_due_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "question_threads", sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "question_threads", sa.Column("answer_audio_file_id", sa.String(length=64), nullable=True)
    )
    op.alter_column("question_threads", "answered_at", new_column_name="answered_at_utc")
    op.add_column(
        "question_threads", sa.Column("decline_reason", sa.String(length=255), nullable=True)
    )
    op.add_column(
        "question_threads", sa.Column("closed_at_utc", sa.DateTime(timezone=True), nullable=True)
    )
    op.alter_column(
        "question_threads",
        "question_text",
        existing_type=sa.VARCHAR(length=1500),
        type_=sa.Text(),
        existing_nullable=False,
    )
    op.alter_column(
        "question_threads",
        "status",
        existing_type=sa.VARCHAR(length=20),
        type_=sa.String(length=25),
        existing_nullable=False,
        existing_server_default=sa.text("'pending'::character varying"),
    )
    op.create_index(
        op.f("ix_question_threads_deadline_at_utc"),
        "question_threads",
        ["deadline_at_utc"],
        unique=False,
    )
    op.create_index(
        op.f("ix_question_threads_payment_id"), "question_threads", ["payment_id"], unique=True
    )
    op.drop_constraint(
        op.f("question_threads_offering_id_fkey"), "question_threads", type_="foreignkey"
    )
    op.drop_constraint(
        op.f("question_threads_mentor_id_fkey"), "question_threads", type_="foreignkey"
    )
    op.create_foreign_key(None, "question_threads", "offerings", ["offering_id"], ["id"])
    op.create_foreign_key(None, "question_threads", "mentor_profiles", ["mentor_id"], ["id"])
    op.drop_column("question_threads", "question_audio_url")
    op.drop_column("question_threads", "answer_audio_url")
    op.drop_constraint(op.f("reviews_booking_id_key"), "reviews", type_="unique")
    op.create_index(op.f("ix_reviews_booking_id"), "reviews", ["booking_id"], unique=True)
    op.create_index(op.f("ix_reviews_mentee_id"), "reviews", ["mentee_id"], unique=False)
    op.add_column(
        "session_bookings", sa.Column("mentee_name", sa.String(length=200), nullable=True)
    )
    op.alter_column(
        "session_bookings", "meeting_url_primary", new_column_name="meeting_url", nullable=True
    )
    op.add_column(
        "session_bookings",
        sa.Column("intake_answers", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column("session_bookings", sa.Column("org_id", sa.String(length=64), nullable=True))
    op.add_column("session_bookings", sa.Column("payment_id", sa.String(length=64), nullable=True))
    op.add_column(
        "session_bookings", sa.Column("payment_url", sa.String(length=1000), nullable=True)
    )
    op.add_column(
        "session_bookings", sa.Column("payment_due_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "session_bookings", sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "session_bookings",
        sa.Column("escrow_released_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "session_bookings",
        sa.Column(
            "has_connection_rescheduled", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )
    op.add_column(
        "session_bookings",
        sa.Column("reschedule_proposals", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column(
        "session_bookings", sa.Column("cancellation_reason", sa.String(length=255), nullable=True)
    )
    op.add_column("session_bookings", sa.Column("refund_amount_toman", sa.Integer(), nullable=True))
    op.add_column(
        "session_bookings", sa.Column("goodwill_credit_toman", sa.Integer(), nullable=True)
    )
    op.add_column(
        "session_bookings", sa.Column("cancelled_by", sa.String(length=64), nullable=True)
    )
    op.add_column(
        "session_bookings", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.drop_constraint(
        op.f("session_bookings_booking_code_key"), "session_bookings", type_="unique"
    )
    op.create_index(
        op.f("ix_session_bookings_booking_code"), "session_bookings", ["booking_code"], unique=True
    )
    op.create_index(
        op.f("ix_session_bookings_payment_id"), "session_bookings", ["payment_id"], unique=True
    )
    op.create_index(
        op.f("ix_session_bookings_start_time_utc"),
        "session_bookings",
        ["start_time_utc"],
        unique=False,
    )
    op.drop_constraint(
        op.f("session_bookings_mentor_id_fkey"), "session_bookings", type_="foreignkey"
    )
    op.drop_constraint(
        op.f("session_bookings_offering_id_fkey"), "session_bookings", type_="foreignkey"
    )
    op.create_foreign_key(None, "session_bookings", "mentor_profiles", ["mentor_id"], ["id"])
    op.create_foreign_key(None, "session_bookings", "offerings", ["offering_id"], ["id"])
    op.drop_column("session_bookings", "meeting_url_fallback")
    op.drop_constraint(op.f("session_notes_booking_id_key"), "session_notes", type_="unique")
    op.create_index(
        op.f("ix_session_notes_booking_id"), "session_notes", ["booking_id"], unique=True
    )
    op.drop_constraint(op.f("slot_holds_mentor_id_fkey"), "slot_holds", type_="foreignkey")
    op.drop_constraint(op.f("slot_holds_offering_id_fkey"), "slot_holds", type_="foreignkey")
    op.create_foreign_key(None, "slot_holds", "mentor_profiles", ["mentor_id"], ["id"])
    op.create_foreign_key(None, "slot_holds", "offerings", ["offering_id"], ["id"])


def downgrade() -> None:
    raise NotImplementedError("Restore the backup taken before 0002; it joins and drops columns")
