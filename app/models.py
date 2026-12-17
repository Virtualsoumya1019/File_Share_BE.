from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, CheckConstraint, DateTime, String, Text, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class FileRecord(Base):
    __tablename__ = "files"

    __table_args__ = (
        CheckConstraint(
            "expires_at IS NOT NULL OR max_downloads IS NOT NULL",
            name="ck_files_has_expiry_limit",
        ),
        CheckConstraint("max_downloads > 0", name="ck_files_positive_download_limit"),
        CheckConstraint(
            "download_count >= 0 AND "
            "(max_downloads IS NULL OR download_count <= max_downloads)",
            name="ck_files_valid_download_count",
        ),
        CheckConstraint("size_bytes >= 0", name="ck_files_nonnegative_size"),
        CheckConstraint("status IN ('pending', 'ready')", name="ck_files_valid_status"),
        CheckConstraint(
            "status <> 'ready' OR share_token_hash IS NOT NULL",
            name="ck_files_ready_has_share_token",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    object_key: Mapped[str] = mapped_column(Text, unique=True)
    original_filename: Mapped[str] = mapped_column(Text)
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(16), server_default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    max_downloads: Mapped[int | None]
    download_count: Mapped[int] = mapped_column(server_default=text("0"))
    share_token_hash: Mapped[str | None] = mapped_column(String(64), unique=True)