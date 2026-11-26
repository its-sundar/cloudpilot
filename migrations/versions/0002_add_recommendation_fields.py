"""Add generated recommendation fields."""

from alembic import op
import sqlalchemy as sa

revision = "0002_recommendation_fields"
down_revision = "0001_architecture_requests"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("architecture_requests", sa.Column("recommendation", sa.Text(), nullable=True))
    op.add_column(
        "architecture_requests", sa.Column("recommendation_model_id", sa.String(length=200), nullable=True)
    )
    op.add_column(
        "architecture_requests",
        sa.Column("recommendation_generated_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("architecture_requests", "recommendation_generated_at")
    op.drop_column("architecture_requests", "recommendation_model_id")
    op.drop_column("architecture_requests", "recommendation")
