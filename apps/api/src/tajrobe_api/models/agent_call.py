"""Calls of tools that change something, so that each acts once. See ``mcp/once.py``."""

from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


class AgentCall(Base):
    __tablename__ = "agent_calls"

    id: Mapped[str] = mapped_column(
        String(64), primary_key=True
    )  # a hash of the person and the key
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    call: Mapped[str] = mapped_column(
        String(64), nullable=False
    )  # a hash of the tool and its values
    answer: Mapped[str | None] = mapped_column(Text)  # locked with the key; empty while unknown
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
