# database-testing

[![CI](https://github.com/lsharp256/database-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/lsharp256/database-testing/actions/workflows/ci.yml)

A pytest suite for **relational database testing** — connection smoke tests,
CRUD round-trips, and constraint enforcement against a real PostgreSQL
instance, with per-test transaction isolation so runs are repeatable and
order-independent.

Built to demonstrate practical database test automation: fixture-driven
connection management, failure-path coverage, and a suite that anyone can run
with one command.

## What's covered

| Area | Tests |
|---|---|
| Connections | open connection, server version, seed query, bad credentials, unreachable host |
| CRUD | insert + read back, targeted update, delete, rollback isolation |
| Constraints | NOT NULL, UNIQUE (username, email), undefined-column errors |

## Quick start

```bash
# 1. Start the disposable database (Docker or Podman)
docker compose up -d        # or: podman-compose up -d

# 2. Install test dependencies
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 3. Run the suite
pytest -v
```

`init.sql` creates the schema and seed data automatically on first boot.
When you're done: `docker compose down`.

### Using your own Postgres

Copy `.env.example` to `.env` (or export the vars) and point
`POSTGRES_HOST` / `POSTGRES_PORT` / `POSTGRES_DB` / `POSTGRES_USER` /
`POSTGRES_PASSWORD` at your instance. `.env` is git-ignored.

## Layout

```
conftest.py          session + per-test transaction fixtures
db_config.py         env-driven connection settings (no hardcoded creds)
test_connections.py  smoke + connection failure paths
test_crud.py         CRUD round-trips inside rolled-back transactions
test_constraints.py  NOT NULL / UNIQUE / error-class assertions
init.sql             schema + seed data for the disposable database
docker-compose.yml   one-command disposable Postgres
```

## Design notes

- **No hardcoded credentials.** Everything comes from the environment
  with safe defaults matching the bundled compose stack.
- **Transaction sandbox.** Each test runs inside a transaction the
  fixture rolls back, so tests never see each other's writes and the
  database stays pristine across unlimited runs.
- **Failures fail loudly.** Failure paths assert the *specific* psycopg2
  error class (`NotNullViolation`, `UniqueViolation`, `OperationalError`)
  rather than just "an error happened".
- **CI-proven.** GitHub Actions runs the full suite against a real
  Postgres service container on every push and PR.

## CI

The [CI workflow](.github/workflows/ci.yml) runs `pytest` on Python 3.11–3.13
against a `postgres:16` service container, schema initialized from `init.sql`.

## License

[MIT](LICENSE)
