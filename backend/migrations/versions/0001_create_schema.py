"""create schema

Revision ID: 0001
Revises:
Create Date: 2026-12-28 14:39:01.451218

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "reminders_enabled",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("email", name="uq_users_email"),
        sa.CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
        sa.CheckConstraint(
            r"email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'",
            name="ck_users_email_format",
        ),
        sa.CheckConstraint(
            "password_hash ~ '[^[:space:]]'", name="ck_users_password_hash_not_blank"
        ),
    )

    op.create_table(
        "categories",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_categories"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_categories_user", ondelete="CASCADE"
        ),
        sa.UniqueConstraint("user_id", "id", name="uq_categories_user_id_id"),
        sa.CheckConstraint(
            "name ~ '[^[:space:]]'", name="ck_categories_name_not_blank"
        ),
    )
    op.create_index(
        "uq_categories_user_id_lower_name",
        "categories",
        ["user_id", sa.literal_column("lower(name)")],
        unique=True,
    )

    op.create_table(
        "reminder_rules",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("days_before", sa.SmallInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_reminder_rules"),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_reminder_rules_user",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("user_id", "id", name="uq_reminder_rules_user_id_id"),
        sa.UniqueConstraint(
            "user_id", "days_before", name="uq_reminder_rules_user_id_days_before"
        ),
        sa.CheckConstraint(
            "days_before BETWEEN 0 AND 60", name="ck_reminder_rules_days_before_range"
        ),
    )

    op.create_table(
        "subscriptions",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("category_id", sa.BigInteger(), nullable=True),
        sa.Column("service_name", sa.String(length=100), nullable=False),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("billing_cycle", sa.String(length=20), nullable=False),
        sa.Column("next_renewal_date", sa.Date(), nullable=True),
        sa.Column(
            "status", sa.String(length=20), server_default="active", nullable=False
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_subscriptions"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_subscriptions_user", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "category_id"],
            ["categories.user_id", "categories.id"],
            name="fk_subscriptions_category",
            ondelete="SET NULL (category_id)",
        ),
        sa.UniqueConstraint("user_id", "id", name="uq_subscriptions_user_id_id"),
        sa.CheckConstraint(
            "service_name ~ '[^[:space:]]'",
            name="ck_subscriptions_service_name_not_blank",
        ),
        sa.CheckConstraint(
            "price >= 0 "
            "AND price <> 'NaN'::numeric "
            "AND price <> 'Infinity'::numeric",
            name="ck_subscriptions_price_finite_non_negative",
        ),
        sa.CheckConstraint(
            "currency ~ '^[A-Z]{3}$'", name="ck_subscriptions_currency_format"
        ),
        sa.CheckConstraint(
            "billing_cycle IN ('weekly', 'monthly', 'quarterly', 'yearly')",
            name="ck_subscriptions_billing_cycle_allowed",
        ),
        sa.CheckConstraint(
            "status IN ('active', 'paused', 'cancelled')",
            name="ck_subscriptions_status_allowed",
        ),
        sa.CheckConstraint(
            "status <> 'active' OR next_renewal_date IS NOT NULL",
            name="ck_subscriptions_active_has_renewal_date",
        ),
    )
    op.create_index(
        "ix_subscriptions_user_id_category_id",
        "subscriptions",
        ["user_id", "category_id"],
        unique=False,
    )
    op.create_index(
        "ix_subscriptions_user_id_next_renewal_date",
        "subscriptions",
        ["user_id", "next_renewal_date"],
        unique=False,
    )

    op.create_table(
        "reminder_notifications",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("subscription_id", sa.BigInteger(), nullable=False),
        sa.Column("renewal_date", sa.Date(), nullable=False),
        sa.Column("days_before", sa.SmallInteger(), nullable=False),
        sa.Column(
            "status", sa.String(length=20), server_default="pending", nullable=False
        ),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_reminder_notifications"),
        sa.ForeignKeyConstraint(
            ["subscription_id"],
            ["subscriptions.id"],
            name="fk_reminder_notifications_subscription",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "subscription_id",
            "renewal_date",
            "days_before",
            name="uq_reminder_notifications_subscription_renewal_days",
        ),
        sa.CheckConstraint(
            "days_before BETWEEN 0 AND 60",
            name="ck_reminder_notifications_days_before_range",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'sent', 'failed')",
            name="ck_reminder_notifications_status_allowed",
        ),
        sa.CheckConstraint(
            "(status = 'sent') = (sent_at IS NOT NULL)",
            name="ck_reminder_notifications_sent_at_matches_status",
        ),
    )

    op.create_table(
        "subscription_reminder_rules",
        sa.Column("subscription_id", sa.BigInteger(), nullable=False),
        sa.Column("reminder_rule_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.PrimaryKeyConstraint(
            "subscription_id",
            "reminder_rule_id",
            name="pk_subscription_reminder_rules",
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "subscription_id"],
            ["subscriptions.user_id", "subscriptions.id"],
            name="fk_subscription_reminder_rules_subscription",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "reminder_rule_id"],
            ["reminder_rules.user_id", "reminder_rules.id"],
            name="fk_subscription_reminder_rules_reminder_rule",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_subscription_reminder_rules_user_id_reminder_rule_id",
        "subscription_reminder_rules",
        ["user_id", "reminder_rule_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "ix_subscription_reminder_rules_user_id_reminder_rule_id",
        table_name="subscription_reminder_rules",
    )
    op.drop_table("subscription_reminder_rules")

    op.drop_table("reminder_notifications")

    op.drop_index(
        "ix_subscriptions_user_id_next_renewal_date", table_name="subscriptions"
    )
    op.drop_index("ix_subscriptions_user_id_category_id", table_name="subscriptions")
    op.drop_table("subscriptions")

    op.drop_table("reminder_rules")

    op.drop_index("uq_categories_user_id_lower_name", table_name="categories")
    op.drop_table("categories")

    op.drop_table("users")
