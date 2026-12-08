"""Constraint enforcement: the database must reject invalid data loudly.

Every test writes inside the per-test transaction sandbox (see conftest.py),
so no invalid data ever survives a test, and each expected failure leaves
the transaction aborted until the fixture rolls it back.
"""

import psycopg2.errors
import pytest


@pytest.mark.parametrize(
    ("username", "email"),
    [
        ("null_user", None),        # NOT NULL on email
        (None, "null@example.com"),  # NOT NULL on username
    ],
    ids=["null_email", "null_username"],
)
def test_not_null_violations_are_rejected(db, username, email):
    with pytest.raises(psycopg2.errors.NotNullViolation):
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email) VALUES (%s, %s)",
                (username, email),
            )


def test_unique_username_enforced(db):
    # Both inserts share one transaction, so the uncommitted first row
    # is already visible when the duplicate hits the unique index.
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s)",
            ("original", "original@example.com"),
        )

    with pytest.raises(psycopg2.errors.UniqueViolation):
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email) VALUES (%s, %s)",
                ("original", "other@example.com"),
            )


def test_unique_email_enforced(db):
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s)",
            ("first", "shared@example.com"),
        )

    with pytest.raises(psycopg2.errors.UniqueViolation):
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email) VALUES (%s, %s)",
                ("second", "shared@example.com"),
            )


def test_bad_sql_raises_the_right_error(db):
    with pytest.raises(psycopg2.errors.UndefinedColumn):
        with db.cursor() as cur:
            cur.execute("SELECT no_such_column FROM test_table")
