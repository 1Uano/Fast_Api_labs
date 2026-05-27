from sqlite3 import Row

from app.db.database import db_connection
from app.schemas.user import UserCreate, UserInDB, UserPublic


class UserRepository:
    def create_user(self, user: UserCreate, password_hash: str, role: str = "user") -> UserPublic:
        with db_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (user.username, str(user.email), password_hash, role),
            )
            connection.commit()
            row = connection.execute(
                """
                SELECT id, username, email, role
                FROM users
                WHERE id = ?
                """,
                (cursor.lastrowid,),
            ).fetchone()

        return self._to_public_user(row)

    def get_by_id(self, user_id: int) -> UserPublic | None:
        with db_connection() as connection:
            row = connection.execute(
                """
                SELECT id, username, email, role
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            ).fetchone()

        return self._to_public_user(row) if row else None

    def get_by_username(self, username: str) -> UserInDB | None:
        with db_connection() as connection:
            row = connection.execute(
                """
                SELECT id, username, email, password_hash, role
                FROM users
                WHERE username = ?
                """,
                (username,),
            ).fetchone()

        return self._to_user_in_db(row) if row else None

    def get_by_email(self, email: str) -> UserPublic | None:
        with db_connection() as connection:
            row = connection.execute(
                """
                SELECT id, username, email, role
                FROM users
                WHERE email = ?
                """,
                (email,),
            ).fetchone()

        return self._to_public_user(row) if row else None

    def list_users(self) -> list[UserPublic]:
        with db_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, username, email, role
                FROM users
                ORDER BY id ASC
                """
            ).fetchall()

        return [self._to_public_user(row) for row in rows]

    @staticmethod
    def _to_public_user(row: Row) -> UserPublic:
        return UserPublic.model_validate(dict(row))

    @staticmethod
    def _to_user_in_db(row: Row) -> UserInDB:
        return UserInDB.model_validate(dict(row))
