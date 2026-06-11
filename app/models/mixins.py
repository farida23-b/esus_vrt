from datetime import datetime, timezone
from sqlalchemy import Column, Boolean, DateTime, text


class SoftDeleteMixin:
    is_deleted = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
        index=True
    )

    deleted_at = Column(
        DateTime,
        nullable=True
    )

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None