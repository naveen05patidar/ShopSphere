from pymongo import AsyncMongoClient
from pymongo.errors import PyMongoError

from app.core.config import settings
from app.database.indexes import create_indexes

client = AsyncMongoClient(settings.MONGODB_URL)

database = client[settings.DATABASE_NAME]


async def connect_to_database() -> tuple[AsyncMongoClient, object]:
    try:
        await client.admin.command("ping")

        await create_indexes(database)

        return client, database

    except PyMongoError:
        await client.close()

        raise


async def close_database_connection() -> None:

    await client.close()

    print("Auth services database connection closed!")
