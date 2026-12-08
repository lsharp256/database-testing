"""Shared pytest fixtures for the database test suite."""

import psycopg2
import pytest

from db_config import connection_settings


@pytest.fixture(scope="session")
def postgres():
    """One connection to the disposable Postgres, open for the whole session.

    psycopg2 runs with autocommit off, so every execute() opens an
    implicit transaction — the per-test `db` fixture rolls those back.
    """
    conn = psycopg2.connect(**connection_settings())
    yield conn
    conn.close()


@pytest.fixture()
def db(postgres):
    """A per-test transaction sandbox.

    Rolls back any transaction a previous test left open, yields the
    connection, then rolls back again on teardown — so tests never see
    each other's writes and the seeded schema stays pristine across
    any number of runs.
    """
    postgres.rollback()
    yield postgres
    postgres.rollback()
