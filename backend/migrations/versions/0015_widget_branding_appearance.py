"""Add widget branding, launcher, and message bubble appearance options."""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0015_widget_branding_appearance"
down_revision = "0014_widget_page_text_selection"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "widgets",
        sa.Column("launcher_shape", sa.String(length=20), server_default="circle", nullable=False),
    )
    op.add_column(
        "widgets",
        sa.Column("launcher_icon", sa.String(length=16), server_default="chat", nullable=False),
    )
    op.add_column("widgets", sa.Column("avatar_url", sa.String(length=2048), nullable=True))
    op.add_column("widgets", sa.Column("user_bubble_color", sa.String(length=7), nullable=True))
    op.add_column(
        "widgets",
        sa.Column("assistant_bubble_color", sa.String(length=7), nullable=True),
    )
    op.create_check_constraint(
        "launcher_shape",
        "widgets",
        "launcher_shape IN ('circle', 'rounded_square', 'pill')",
    )
    op.create_check_constraint(
        "launcher_icon",
        "widgets",
        "launcher_icon IN ('chat', 'sparkles', 'help', 'headset')",
    )


def downgrade() -> None:
    op.drop_constraint("launcher_icon", "widgets", type_="check")
    op.drop_constraint("launcher_shape", "widgets", type_="check")
    op.drop_column("widgets", "assistant_bubble_color")
    op.drop_column("widgets", "user_bubble_color")
    op.drop_column("widgets", "avatar_url")
    op.drop_column("widgets", "launcher_icon")
    op.drop_column("widgets", "launcher_shape")
