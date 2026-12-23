"""SQLAlchemy models for this service. Only this service reads these tables.

Example:

    from sqlalchemy import String
    from sqlalchemy.orm import Mapped, mapped_column

    class Thing(Base):
        __tablename__ = "things"
        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str] = mapped_column(String(100))
"""

from app.db import Base  # noqa: F401
