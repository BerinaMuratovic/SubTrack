"""The schema that the approved requirements describe, written by hand.

Sources: R1 to R21 and D19 in requirements.md, and the list of names in Group 3 of
plan.md, both of Phase 2. The table sessions comes from R15 of Phase 3. Never
generate or copy this file from the models, the migrations or the database.
Otherwise, the tests could not find a mistake in them.

Types, defaults and definitions use PostgreSQL's own notation:

    BIGINT       -> bigint
    SMALLINT     -> smallint
    VARCHAR(50)  -> character varying(50)
    TIMESTAMPTZ  -> timestamp with time zone
"""

from typing import NamedTuple


class Column(NamedTuple):
    type: str
    required: bool = True
    default: str | None = None
    # True means GENERATED ALWAYS AS IDENTITY (D19).
    identity: bool = False


class Table(NamedTuple):
    columns: dict[str, Column]
    # Primary key, foreign keys and unique rules.
    keys: dict[str, str]
    # Only the names. test_rules.py proves what the conditions do.
    checks: tuple[str, ...] = ()
    # Without the indexes that PostgreSQL creates for primary keys and unique rules.
    indexes: dict[str, str] = {}


EXPECTED_SCHEMA = {
    # R1
    "users": Table(
        columns={
            "id": Column("bigint", identity=True),
            "email": Column("character varying(254)"),
            "password_hash": Column("character varying(255)"),
            "reminders_enabled": Column("boolean", default="true"),
            "created_at": Column("timestamp with time zone", default="now()"),
            "updated_at": Column("timestamp with time zone", default="now()"),
        },
        keys={
            "pk_users": "PRIMARY KEY (id)",
            # R19
            "uq_users_email": "UNIQUE (email)",
        },
        # R17
        checks=(
            "ck_users_email_lowercase",
            "ck_users_email_format",
            "ck_users_password_hash_not_blank",
        ),
    ),
    # R2
    "categories": Table(
        columns={
            "id": Column("bigint", identity=True),
            "user_id": Column("bigint"),
            "name": Column("character varying(50)"),
            "created_at": Column("timestamp with time zone", default="now()"),
        },
        keys={
            "pk_categories": "PRIMARY KEY (id)",
            # R8
            "fk_categories_user": (
                "FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE"
            ),
            # R11
            "uq_categories_user_id_id": "UNIQUE (user_id, id)",
        },
        # R17
        checks=("ck_categories_name_not_blank",),
        # R12. PostgreSQL adds ::text itself.
        indexes={
            "uq_categories_user_id_lower_name": (
                "CREATE UNIQUE INDEX uq_categories_user_id_lower_name "
                "ON public.categories USING btree (user_id, lower((name)::text))"
            ),
        },
    ),
    # R3
    "subscriptions": Table(
        columns={
            "id": Column("bigint", identity=True),
            "user_id": Column("bigint"),
            "category_id": Column("bigint", required=False),
            "service_name": Column("character varying(100)"),
            "price": Column("numeric(10,2)"),
            "currency": Column("character varying(3)"),
            "billing_cycle": Column("character varying(20)"),
            "next_renewal_date": Column("date", required=False),
            "status": Column(
                "character varying(20)", default="'active'::character varying"
            ),
            "notes": Column("text", required=False),
            "created_at": Column("timestamp with time zone", default="now()"),
            "updated_at": Column("timestamp with time zone", default="now()"),
        },
        keys={
            "pk_subscriptions": "PRIMARY KEY (id)",
            # R8
            "fk_subscriptions_user": (
                "FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE"
            ),
            # R8, R9 and R13
            "fk_subscriptions_category": (
                "FOREIGN KEY (user_id, category_id) REFERENCES categories(user_id, id) "
                "ON DELETE SET NULL (category_id)"
            ),
            # R11
            "uq_subscriptions_user_id_id": "UNIQUE (user_id, id)",
        },
        # R17 and R18
        checks=(
            "ck_subscriptions_service_name_not_blank",
            "ck_subscriptions_price_finite_non_negative",
            "ck_subscriptions_currency_format",
            "ck_subscriptions_billing_cycle_allowed",
            "ck_subscriptions_status_allowed",
            "ck_subscriptions_active_has_renewal_date",
        ),
        # R21
        indexes={
            "ix_subscriptions_user_id_next_renewal_date": (
                "CREATE INDEX ix_subscriptions_user_id_next_renewal_date "
                "ON public.subscriptions USING btree (user_id, next_renewal_date)"
            ),
            "ix_subscriptions_user_id_category_id": (
                "CREATE INDEX ix_subscriptions_user_id_category_id "
                "ON public.subscriptions USING btree (user_id, category_id)"
            ),
        },
    ),
    # R4
    "reminder_rules": Table(
        columns={
            "id": Column("bigint", identity=True),
            "user_id": Column("bigint"),
            "days_before": Column("smallint"),
            "created_at": Column("timestamp with time zone", default="now()"),
        },
        keys={
            "pk_reminder_rules": "PRIMARY KEY (id)",
            # R8
            "fk_reminder_rules_user": (
                "FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE"
            ),
            # R11
            "uq_reminder_rules_user_id_id": "UNIQUE (user_id, id)",
            # R19
            "uq_reminder_rules_user_id_days_before": "UNIQUE (user_id, days_before)",
        },
        # R17
        checks=("ck_reminder_rules_days_before_range",),
    ),
    # R5
    "subscription_reminder_rules": Table(
        columns={
            "subscription_id": Column("bigint"),
            "reminder_rule_id": Column("bigint"),
            "user_id": Column("bigint"),
        },
        keys={
            # R19
            "pk_subscription_reminder_rules": (
                "PRIMARY KEY (subscription_id, reminder_rule_id)"
            ),
            # R8 and R10
            "fk_subscription_reminder_rules_subscription": (
                "FOREIGN KEY (user_id, subscription_id) "
                "REFERENCES subscriptions(user_id, id) ON DELETE CASCADE"
            ),
            "fk_subscription_reminder_rules_reminder_rule": (
                "FOREIGN KEY (user_id, reminder_rule_id) "
                "REFERENCES reminder_rules(user_id, id) ON DELETE CASCADE"
            ),
        },
        # R21
        indexes={
            "ix_subscription_reminder_rules_user_id_reminder_rule_id": (
                "CREATE INDEX ix_subscription_reminder_rules_user_id_reminder_rule_id "
                "ON public.subscription_reminder_rules "
                "USING btree (user_id, reminder_rule_id)"
            ),
        },
    ),
    # R6
    "reminder_notifications": Table(
        columns={
            "id": Column("bigint", identity=True),
            "subscription_id": Column("bigint"),
            "renewal_date": Column("date"),
            "days_before": Column("smallint"),
            "status": Column(
                "character varying(20)", default="'pending'::character varying"
            ),
            "sent_at": Column("timestamp with time zone", required=False),
            "created_at": Column("timestamp with time zone", default="now()"),
        },
        keys={
            "pk_reminder_notifications": "PRIMARY KEY (id)",
            # R8
            "fk_reminder_notifications_subscription": (
                "FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) "
                "ON DELETE CASCADE"
            ),
            # R19
            "uq_reminder_notifications_subscription_renewal_days": (
                "UNIQUE (subscription_id, renewal_date, days_before)"
            ),
        },
        # R17
        checks=(
            "ck_reminder_notifications_days_before_range",
            "ck_reminder_notifications_status_allowed",
            "ck_reminder_notifications_sent_at_matches_status",
        ),
    ),
    # R15 of Phase 3
    "sessions": Table(
        columns={
            "id": Column("bigint", identity=True),
            "user_id": Column("bigint"),
            "token_hash": Column("character varying(64)"),
            "created_at": Column("timestamp with time zone", default="now()"),
            "expires_at": Column("timestamp with time zone"),
        },
        keys={
            "pk_sessions": "PRIMARY KEY (id)",
            "fk_sessions_user": (
                "FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE"
            ),
            "uq_sessions_token_hash": "UNIQUE (token_hash)",
        },
        checks=(
            "ck_sessions_token_hash_format",
            "ck_sessions_expires_after_creation",
        ),
        indexes={
            "ix_sessions_user_id": (
                "CREATE INDEX ix_sessions_user_id ON public.sessions "
                "USING btree (user_id)"
            ),
        },
    ),
}
