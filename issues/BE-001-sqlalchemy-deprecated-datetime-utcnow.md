# Deprecated datetime.datetime.utcnow Usage in SQLAlchemy Models

**Status:** Closed  
**Severity:** Low  
**Area:** Backend  
**Evidence:** 
- `apps/api/src/tajrobe_api/models/` (multiple models, e.g. `booking.py`, `hold.py`, `note.py`, `dispute.py`).
- 31 `DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version. Use timezone-aware objects to represent datetimes in UTC: datetime.datetime.now(datetime.UTC)` emitted during `pytest` execution.

**Description:**
SQLAlchemy column definitions use `default=datetime.utcnow` or `onupdate=datetime.utcnow`, which is deprecated in Python 3.12+ and scheduled for removal in future Python versions.

**Impact:**
Produces 31 warnings during test runs and will cause breaking `AttributeError` exceptions when running on future Python releases that remove `datetime.utcnow`.

**Remediation:**
1. Import `timezone` or `UTC` from `datetime`.
2. Update all SQLAlchemy model column defaults from `default=datetime.utcnow` to `default=lambda: datetime.now(timezone.utc)`.
3. Update all business service timestamp generations to use `datetime.now(timezone.utc)`.

**Related:**
- [docs/rules/engineering-handbook.md §6](../../docs/rules/engineering-handbook.md)

**Resolution:**
Replaced all legacy `datetime.utcnow` occurrences with timezone-aware `lambda: datetime.now(UTC)` in `SlotHold` (`hold.py`), `MentorProfile` (`mentor.py`), and `Offering` (`offering.py`). Verified with pytest suite running with zero `DeprecationWarning`s.

