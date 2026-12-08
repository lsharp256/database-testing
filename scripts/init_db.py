"""Apply init.sql to an already-running Postgres.

Used by CI (where the service container starts before checkout, so the
schema can't be mounted into the container) and by anyone running the
suite against their own Postgres without Docker:

    python scripts/init_db.py

Reads the same env vars as the tests (see db_config.py / .env.example).
Exits non-zero if the database never becomes ready, so it doubles as
a readiness gate for CI.
"""

import sys
import time
from pathlib import Path

import psycopg2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from db_config import connection_settings  # noqa: E402

INIT_SQL = Path(__file__).resolve().parent.parent / "init.sql"


def main() -> int:
    settings = connection_settings()
    deadline_attempts = 30

    for attempt in range(1, deadline_attempts + 1):
        try:
            conn = psycopg2.connect(**settings)
            break
        except psycopg2.OperationalError:
            print(f"waiting for postgres... ({attempt}/{deadline_attempts})")
            time.sleep(1)
    else:
        print("postgres never became ready", file=sys.stderr)
        return 1

    with conn, conn.cursor() as cur:
        cur.execute(INIT_SQL.read_text())

        cur.execute("SELECT COUNT(*) FROM test_table")
        seed_rows = cur.fetchone()[0]

    conn.close()
    print(f"schema applied; test_table has {seed_rows} seed rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
