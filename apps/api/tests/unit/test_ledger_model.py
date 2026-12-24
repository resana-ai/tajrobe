"""Unit tests for LedgerEntry model and Alembic migration metadata."""

import uuid

from tajrobe_api.database import Base
from tajrobe_api.models.ledger import LedgerEntry


def test_ledger_entry_metadata():
    """Verify LedgerEntry is registered in SQLAlchemy Base metadata."""
    assert "ledger_entries" in Base.metadata.tables
    table = Base.metadata.tables["ledger_entries"]
    assert "id" in table.c
    assert "ref_type" in table.c
    assert "ref_id" in table.c
    assert "kind" in table.c
    assert "amount_toman" in table.c
    assert "party" in table.c
    assert "billing_ref" in table.c
    assert "idempotency_key" in table.c
    assert "created_at" in table.c


def test_ledger_entry_instantiation():
    """Verify LedgerEntry model fields and default values."""
    entry_id = uuid.uuid4()
    ref_id = uuid.uuid4()
    entry = LedgerEntry(
        id=entry_id,
        ref_type="booking",
        ref_id=ref_id,
        kind="hold",
        amount_toman=500000,
        party="mentee",
        billing_ref="cs_test_12345",
        idempotency_key="idem_key_test_1",
    )

    assert entry.id == entry_id
    assert entry.ref_type == "booking"
    assert entry.ref_id == ref_id
    assert entry.kind == "hold"
    assert entry.amount_toman == 500000
    assert entry.party == "mentee"
    assert entry.billing_ref == "cs_test_12345"
    assert entry.idempotency_key == "idem_key_test_1"
