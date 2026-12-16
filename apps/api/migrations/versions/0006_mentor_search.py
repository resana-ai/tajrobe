"""Mentors are found in the database, by the words of their profile in one spelling.

Revision ID: 0006
Revises: 0005
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY
from tajrobe_api.services.text_normalizer import index_words

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name in ("search_words", "skill_words"):
        op.add_column(
            "mentor_profiles",
            sa.Column(name, ARRAY(sa.Text()), server_default="{}", nullable=False),
        )
    mentors = sa.table(
        "mentor_profiles",
        sa.column("id", sa.Uuid()),
        *(
            sa.column(name, sa.Text())
            for name in (
                "display_name",
                "headline",
                "bio",
                "industry",
                "company_name",
                "company_display_mode",
            )
        ),
        sa.column("skills", sa.JSON()),
        sa.column("search_words", ARRAY(sa.Text())),
        sa.column("skill_words", ARRAY(sa.Text())),
    )
    connection = op.get_bind()
    for row in connection.execute(sa.select(mentors)).mappings().all():
        company = row["company_name"] if row["company_display_mode"] == "named" else None
        skills = index_words(*(row["skills"] or []))
        texts = (row["display_name"], row["headline"], row["bio"], row["industry"], company or "")
        connection.execute(
            sa.update(mentors)
            .where(mentors.c.id == row["id"])
            .values(skill_words=skills, search_words=sorted({*skills, *index_words(*texts)}))
        )
    for name, column in (("search", "search_words"), ("skills", "skill_words")):
        op.create_index(
            f"ix_mentor_profiles_{name}",
            "mentor_profiles",
            [sa.text(f"array_to_tsvector({column})")],
            postgresql_using="gin",
        )


def downgrade() -> None:
    op.drop_index("ix_mentor_profiles_skills", "mentor_profiles")
    op.drop_index("ix_mentor_profiles_search", "mentor_profiles")
    op.drop_column("mentor_profiles", "skill_words")
    op.drop_column("mentor_profiles", "search_words")
