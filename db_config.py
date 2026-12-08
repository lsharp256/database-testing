"""Shared database connection settings.

Reads everything from the environment so the same suite runs unchanged
against a local docker-compose stack, a CI service container, or any
Postgres you point it at. Defaults match docker-compose.yml, meaning
``docker compose up -d && pytest`` works with no configuration at all.
"""

import os

_SOURCES = {
    "host": ("POSTGRES_HOST", "localhost"),
    "port": ("POSTGRES_PORT", "5432"),
    "dbname": ("POSTGRES_DB", "testdb"),
    "user": ("POSTGRES_USER", "testuser"),
    "password": ("POSTGRES_PASSWORD", "testpassword"),
}


def connection_settings(**overrides):
    """Build psycopg2 connection kwargs from env vars with test defaults.

    Any kwarg passed here wins over both env vars and defaults, which is
    how the failure-path tests connect (bad credentials, dead ports...).
    """
    settings = {
        key: os.getenv(env_var, default)
        for key, (env_var, default) in _SOURCES.items()
    }
    settings.update(overrides)
    return settings
