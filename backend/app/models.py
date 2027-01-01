"""Describes the seven database tables.

These models only describe the tables. The tables are created by Alembic.

All relationships are read-only (viewonly=True). To connect rows, set the ID
columns, such as category_id. Assigning a relationship is not saved.
"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Identity,
    Index,
    Numeric,
    PrimaryKeyConstraint,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """The class that all models are built on. Base.metadata lists their tables."""


class User(Base):
    """One private account per person."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True))
    email: Mapped[str] = mapped_column(String(254))
    # Never contains an actual password.
    password_hash: Mapped[str] = mapped_column(String(255))
    reminders_enabled: Mapped[bool] = mapped_column(Boolean, server_default=true())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # SQLAlchemy sets this when a row is edited. A direct SQL change does not.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    categories: Mapped[list["Category"]] = relationship(
        back_populates="user", viewonly=True
    )
    subscriptions: Mapped[list["Subscription"]] = relationship(
        back_populates="user", viewonly=True
    )
    reminder_rules: Mapped[list["ReminderRule"]] = relationship(
        back_populates="user", viewonly=True
    )

    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_users"),
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
        CheckConstraint(
            r"email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'",
            name="ck_users_email_format",
        ),
        CheckConstraint(
            "password_hash ~ '[^[:space:]]'", name="ck_users_password_hash_not_blank"
        ),
    )


class Category(Base):
    """A user's own group for subscriptions."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True))
    user_id: Mapped[int] = mapped_column(BigInteger)
    name: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="categories", viewonly=True)
    subscriptions: Mapped[list["Subscription"]] = relationship(
        back_populates="category", viewonly=True
    )

    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_categories"),
        ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_categories_user", ondelete="CASCADE"
        ),
        # Needed by the composite foreign key of subscriptions.
        UniqueConstraint("user_id", "id", name="uq_categories_user_id_id"),
        CheckConstraint("name ~ '[^[:space:]]'", name="ck_categories_name_not_blank"),
        # Names are unique per user, ignoring capitals. Only an index can do this,
        # because a table constraint cannot contain an expression.
        Index(
            "uq_categories_user_id_lower_name", "user_id", func.lower(name), unique=True
        ),
    )


class Subscription(Base):
    """A service that a user pays for."""

    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True))
    user_id: Mapped[int] = mapped_column(BigInteger)
    category_id: Mapped[int | None] = mapped_column(BigInteger)
    service_name: Mapped[str] = mapped_column(String(100))
    # The price for one billing cycle.
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    currency: Mapped[str] = mapped_column(String(3))
    billing_cycle: Mapped[str] = mapped_column(String(20))
    # The anchor: the date that the user entered. The API calls it renewal_date. The
    # actual next renewal is calculated from it and never stored.
    next_renewal_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), server_default="active")
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # SQLAlchemy sets this when a row is edited. A direct SQL change does not.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="subscriptions", viewonly=True)
    category: Mapped[Category | None] = relationship(
        back_populates="subscriptions", viewonly=True
    )
    reminder_rules: Mapped[list["ReminderRule"]] = relationship(
        secondary="subscription_reminder_rules",
        back_populates="subscriptions",
        viewonly=True,
    )
    reminder_notifications: Mapped[list["ReminderNotification"]] = relationship(
        back_populates="subscription", viewonly=True
    )

    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_subscriptions"),
        ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_subscriptions_user", ondelete="CASCADE"
        ),
        # The category must belong to the same user. Deleting it empties only
        # category_id, so the subscription keeps its owner.
        ForeignKeyConstraint(
            ["user_id", "category_id"],
            ["categories.user_id", "categories.id"],
            name="fk_subscriptions_category",
            ondelete="SET NULL (category_id)",
        ),
        # Needed by a composite foreign key of subscription_reminder_rules.
        UniqueConstraint("user_id", "id", name="uq_subscriptions_user_id_id"),
        CheckConstraint(
            "service_name ~ '[^[:space:]]'",
            name="ck_subscriptions_service_name_not_blank",
        ),
        # PostgreSQL treats NaN as greater than every number, so price >= 0 is
        # not enough.
        CheckConstraint(
            "price >= 0 "
            "AND price <> 'NaN'::numeric "
            "AND price <> 'Infinity'::numeric",
            name="ck_subscriptions_price_finite_non_negative",
        ),
        CheckConstraint(
            "currency ~ '^[A-Z]{3}$'", name="ck_subscriptions_currency_format"
        ),
        CheckConstraint(
            "billing_cycle IN ('weekly', 'monthly', 'quarterly', 'yearly')",
            name="ck_subscriptions_billing_cycle_allowed",
        ),
        CheckConstraint(
            "status IN ('active', 'paused', 'cancelled')",
            name="ck_subscriptions_status_allowed",
        ),
        CheckConstraint(
            "status <> 'active' OR next_renewal_date IS NOT NULL",
            name="ck_subscriptions_active_has_renewal_date",
        ),
        Index(
            "ix_subscriptions_user_id_next_renewal_date", "user_id", "next_renewal_date"
        ),
        Index("ix_subscriptions_user_id_category_id", "user_id", "category_id"),
    )


class ReminderRule(Base):
    """A user's reusable reminder preference, such as 7 days before renewal."""

    __tablename__ = "reminder_rules"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True))
    user_id: Mapped[int] = mapped_column(BigInteger)
    days_before: Mapped[int] = mapped_column(SmallInteger)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="reminder_rules", viewonly=True)
    subscriptions: Mapped[list[Subscription]] = relationship(
        secondary="subscription_reminder_rules",
        back_populates="reminder_rules",
        viewonly=True,
    )

    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_reminder_rules"),
        ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_reminder_rules_user", ondelete="CASCADE"
        ),
        # Needed by a composite foreign key of subscription_reminder_rules.
        UniqueConstraint("user_id", "id", name="uq_reminder_rules_user_id_id"),
        UniqueConstraint(
            "user_id", "days_before", name="uq_reminder_rules_user_id_days_before"
        ),
        CheckConstraint(
            "days_before BETWEEN 0 AND 60", name="ck_reminder_rules_days_before_range"
        ),
    )


class SubscriptionReminderRule(Base):
    """Connects a subscription with a reminder rule of the same user."""

    __tablename__ = "subscription_reminder_rules"

    subscription_id: Mapped[int] = mapped_column(BigInteger)
    reminder_rule_id: Mapped[int] = mapped_column(BigInteger)
    # The owner of both the subscription and the rule.
    user_id: Mapped[int] = mapped_column(BigInteger)

    __table_args__ = (
        PrimaryKeyConstraint(
            "subscription_id",
            "reminder_rule_id",
            name="pk_subscription_reminder_rules",
        ),
        # Both foreign keys contain user_id, so both rows must have the same owner.
        ForeignKeyConstraint(
            ["user_id", "subscription_id"],
            ["subscriptions.user_id", "subscriptions.id"],
            name="fk_subscription_reminder_rules_subscription",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["user_id", "reminder_rule_id"],
            ["reminder_rules.user_id", "reminder_rules.id"],
            name="fk_subscription_reminder_rules_reminder_rule",
            ondelete="CASCADE",
        ),
        Index(
            "ix_subscription_reminder_rules_user_id_reminder_rule_id",
            "user_id",
            "reminder_rule_id",
        ),
    )


class ReminderNotification(Base):
    """A recorded reminder, so that the same one is not sent twice."""

    __tablename__ = "reminder_notifications"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True))
    subscription_id: Mapped[int] = mapped_column(BigInteger)
    renewal_date: Mapped[date] = mapped_column(Date)
    # Copied from the rule, so that the history survives rule changes.
    days_before: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[str] = mapped_column(String(20), server_default="pending")
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    subscription: Mapped[Subscription] = relationship(
        back_populates="reminder_notifications", viewonly=True
    )

    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_reminder_notifications"),
        ForeignKeyConstraint(
            ["subscription_id"],
            ["subscriptions.id"],
            name="fk_reminder_notifications_subscription",
            ondelete="CASCADE",
        ),
        # Shorter than the usual pattern, because PostgreSQL allows only 63 characters.
        UniqueConstraint(
            "subscription_id",
            "renewal_date",
            "days_before",
            name="uq_reminder_notifications_subscription_renewal_days",
        ),
        CheckConstraint(
            "days_before BETWEEN 0 AND 60",
            name="ck_reminder_notifications_days_before_range",
        ),
        CheckConstraint(
            "status IN ('pending', 'sent', 'failed')",
            name="ck_reminder_notifications_status_allowed",
        ),
        CheckConstraint(
            "(status = 'sent') = (sent_at IS NOT NULL)",
            name="ck_reminder_notifications_sent_at_matches_status",
        ),
    )


class UserSession(Base):
    """A login in one browser. It ends at expires_at or when the user logs out."""

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True))
    user_id: Mapped[int] = mapped_column(BigInteger)
    # The SHA-256 hash of the token. The token itself is never stored.
    token_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_sessions"),
        ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_sessions_user", ondelete="CASCADE"
        ),
        UniqueConstraint("token_hash", name="uq_sessions_token_hash"),
        CheckConstraint(
            "token_hash ~ '^[0-9a-f]{64}$'", name="ck_sessions_token_hash_format"
        ),
        CheckConstraint(
            "expires_at > created_at", name="ck_sessions_expires_after_creation"
        ),
        Index("ix_sessions_user_id", "user_id"),
    )
