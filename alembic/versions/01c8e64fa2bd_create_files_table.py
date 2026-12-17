"""Create the files table."""

import sqlalchemy as sa
from alembic import op

revision = "01c8e64fa2bd"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "files",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("object_key", sa.Text(), nullable=False, unique=True),
        sa.Column("original_filename", sa.Text(), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(16), server_default="pending", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("max_downloads", sa.Integer(), nullable=True),
        sa.Column("download_count", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("share_token_hash", sa.String(64), nullable=True, unique=True),
        sa.CheckConstraint(
            "expires_at IS NOT NULL OR max_downloads IS NOT NULL",
            name="ck_files_has_expiry_limit",
        ),
        sa.CheckConstraint("max_downloads > 0", name="ck_files_positive_download_limit"),
        sa.CheckConstraint(
            "download_count >= 0 AND "
            "(max_downloads IS NULL OR download_count <= max_downloads)",
            name="ck_files_valid_download_count",
        ),
        sa.CheckConstraint("size_bytes >= 0", name="ck_files_nonnegative_size"),
        sa.CheckConstraint("status IN ('pending', 'ready')", name="ck_files_valid_status"),
        sa.CheckConstraint(
            "status <> 'ready' OR share_token_hash IS NOT NULL",
            name="ck_files_ready_has_share_token",
        ),
    )


def downgrade() -> None:
    op.drop_table("files")
