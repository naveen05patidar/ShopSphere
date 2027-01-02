from pymongo import ASCENDING
from pymongo.asynchronous.database import AsyncDatabase


async def create_indexes(database: AsyncDatabase) -> None:
    await create_credential_indexes(database)
    await create_refresh_session_indexes(database)
    await create_password_reset_indexes(database)


async def create_credential_indexes(database: AsyncDatabase) -> None:
    credentials = database["credentials"]

    await credentials.create_index(
        [("user_id", ASCENDING)],
        unique=True,
        name="credentials_user_id_unique",
    )

    await credentials.create_index(
        [("email", ASCENDING)],
        unique=True,
        partialFilterExpression={"email": {"$type": "string"}},
        name="credentials_email_unique",
    )

    await credentials.create_index(
        [("phone", ASCENDING)],
        unique=True,
        partialFilterExpression={"phone": {"$type": "string"}},
        name="credentials_phone_unique",
    )


async def create_refresh_session_indexes(database: AsyncDatabase) -> None:
    refresh_sessions = database["refresh_sessions"]

    await refresh_sessions.create_index(
        [("expires_at", ASCENDING)],
        expireAfterSeconds=0,
        name="refresh_sessions_expiry_ttl",
    )

    await refresh_sessions.create_index(
        [("session_id", ASCENDING)],
        unique=True,
        name="refresh_sessions_session_id_unique",
    )

    await refresh_sessions.create_index(
        [("user_id", ASCENDING)],
        name="refresh_sessions_user_id",
    )

    await refresh_sessions.create_index(
        [("token_hash", ASCENDING)],
        unique=True,
        name="refresh_sessions_token_hash_unique",
    )


async def create_password_reset_indexes(database: AsyncDatabase) -> None:
    password_reset_tokens = database["password_reset_tokens"]

    await password_reset_tokens.create_index(
        [("token_hash", ASCENDING)],
        unique=True,
        name="password_reset_token_hash_unique",
    )

    await password_reset_tokens.create_index(
        [("user_id", ASCENDING)],
        name="password_reset_user_id",
    )

    await password_reset_tokens.create_index(
        [("expires_at", ASCENDING)],
        expireAfterSeconds=0,
        name="password_reset_expiry_ttl",
    )
