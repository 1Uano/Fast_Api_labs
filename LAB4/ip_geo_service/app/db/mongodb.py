from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import get_settings

client: AsyncIOMotorClient | None = None
database: AsyncIOMotorDatabase | None = None


async def connect_to_mongo() -> None:
    global client, database

    settings = get_settings()
    client = AsyncIOMotorClient(settings.mongodb_url)
    database = client[settings.mongodb_db_name]
    await create_indexes(database)


async def close_mongo_connection() -> None:
    global client, database

    if client is not None:
        client.close()
    client = None
    database = None


async def create_indexes(db: AsyncIOMotorDatabase) -> None:
    await db["users"].create_index("username", unique=True)
    await db["users"].create_index("email", unique=True)
    await db["geo_requests"].create_index([("user_id", 1), ("requested_at", -1)])


def get_database() -> AsyncIOMotorDatabase:
    if database is None:
        raise RuntimeError("Підключення до MongoDB ще не ініціалізовано.")
    return database
