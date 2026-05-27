from app.core.security import hash_password
from app.db.database import db_connection


def init_db() -> None:
    create_users_table()
    create_default_admin()


def create_users_table() -> None:
    with db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
                    CHECK (role IN ('user', 'admin'))
            )
            """
        )
        connection.commit()


def create_default_admin() -> None:
    with db_connection() as connection:
        existing_admin = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            ("admin",),
        ).fetchone()

        if existing_admin is not None:
            return

        connection.execute(
            """
            INSERT INTO users (username, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (
                "admin",
                "admin@kharkiv.local",
                hash_password("admin123"),
                "admin",
            ),
        )
        connection.commit()
