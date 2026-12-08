"""CRUD round-trips, each isolated inside a rolled-back transaction."""


def test_insert_and_read_back(db):
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s) RETURNING id",
            ("roundtrip", "roundtrip@example.com"),
        )
        new_id = cur.fetchone()[0]

        cur.execute("SELECT username, email FROM users WHERE id = %s", (new_id,))
        row = cur.fetchone()

    assert row == ("roundtrip", "roundtrip@example.com")


def test_update_changes_only_target_row(db):
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s), (%s, %s)",
            ("keepme", "keepme@example.com", "changeme", "changeme@example.com"),
        )
        cur.execute(
            "UPDATE users SET email = %s WHERE username = 'changeme'",
            ("updated@example.com",),
        )

        cur.execute("SELECT email FROM users WHERE username = 'changeme'")
        changed = cur.fetchone()[0]
        cur.execute("SELECT email FROM users WHERE username = 'keepme'")
        untouched = cur.fetchone()[0]

    assert changed == "updated@example.com"
    assert untouched == "keepme@example.com"


def test_delete_removes_row(db):
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s)",
            ("deleteme", "deleteme@example.com"),
        )
        cur.execute("DELETE FROM users WHERE username = 'deleteme'")
        cur.execute("SELECT COUNT(*) FROM users WHERE username = 'deleteme'")

        assert cur.fetchone()[0] == 0


def test_transaction_rollback_leaves_no_trace(db, postgres):
    """The sandbox guarantee: data written in one test never leaks out."""
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s)",
            ("ghost", "ghost@example.com"),
        )

    postgres.rollback()

    with postgres.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM users WHERE username = 'ghost'")
        assert cur.fetchone()[0] == 0
