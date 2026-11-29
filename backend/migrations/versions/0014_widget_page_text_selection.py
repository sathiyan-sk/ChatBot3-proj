"""Add per-widget page text selection control."""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0014_widget_page_text_selection"
down_revision = "0013_widget_position_size"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "widgets",
        sa.Column(
            "page_text_selection_enabled",
            sa.Boolean(),
            server_default=sa.true(),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("widgets", "page_text_selection_enabled")
