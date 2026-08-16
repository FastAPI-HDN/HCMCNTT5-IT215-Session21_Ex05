from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey
)

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    password = Column(
        String(255),
        nullable=False
    )

    role = Column(
        String(50),
        nullable=False,
        default="student"
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
    )

    failed_login_attempts = Column(
        Integer,
        nullable=False,
        default=0
    )

    locked_until = Column(
        DateTime,
        nullable=True
    )

    last_login = Column(
        DateTime,
        nullable=True
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )


class LoginHistory(Base):
    __tablename__ = "login_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    email = Column(
        String(255),
        nullable=False
    )

    ip_address = Column(
        String(100),
        nullable=True
    )

    user_agent = Column(
        String(500),
        nullable=True
    )

    success = Column(
        Boolean,
        nullable=False
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )