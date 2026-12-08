"""Smoke tests: can we reach the database and run a query at all?"""

import pytest


def test_connection_is_open(postgres):
    assert not postgres.closed


def test_server_version(postgres):
    with postgres.cursor() as cur:
        cur.execute("SELECT version()")
        version = cur.fetchone()[0]
    assert "PostgreSQL" in version


def test_seed_query_returns_rows(postgres):
    with postgres.cursor() as cur:
        cur.execute("SELECT * FROM test_table")
        rows = cur.fetchall()
    assert len(rows) >= 1
    assert len(rows[0]) == 2  # id, label


def test_connection_is_usable_after_query(postgres):
    with postgres.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM test_table")
        assert cur.fetchone()[0] >= 1
    assert not postgres.closed


class TestConnectionFailures:
    """Failure paths: the suite should report these clearly, not hang."""

    def test_bad_credentials_are_rejected(self):
        import psycopg2

        from db_config import connection_settings

        with pytest.raises(psycopg2.OperationalError):
            psycopg2.connect(**connection_settings(password="wrong"))

    def test_unreachable_host_raises(self):
        import psycopg2

        from db_config import connection_settings

        with pytest.raises(psycopg2.OperationalError):
            psycopg2.connect(
                **connection_settings(host="localhost", port="54329"),
                connect_timeout=2,
            )
