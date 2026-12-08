-- Schema + seed data for the disposable test database.
-- Applied automatically by docker-compose on first boot, and by
-- scripts/init_db.py in CI (or against your own Postgres).
-- Idempotent: safe to re-run, always leaves a known clean state.

DROP TABLE IF EXISTS users, test_table CASCADE;

CREATE TABLE users (
    id         SERIAL PRIMARY KEY,
    username   VARCHAR(50)  NOT NULL UNIQUE,
    email      VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP   NOT NULL DEFAULT NOW()
);

CREATE TABLE test_table (
    id    SERIAL PRIMARY KEY,
    label VARCHAR(100) NOT NULL
);

-- Two seed rows: the connection/query smoke tests expect at least one.
INSERT INTO test_table (label) VALUES ('seed-row-one'), ('seed-row-two');
