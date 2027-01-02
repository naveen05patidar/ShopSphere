from datetime import datetime, timezone

from pymongo.asynchronous.database import AsyncDatabase

from app.models.refresh_session import create_refresh_session_document


async def create_refresh_session(
    database: AsyncDatabase,
    session_id: str,
    user_id: str,
    token_hash: str,
    expires_at: datetime,
    revoked_at: datetime | None,
    created_at: datetime,
) -> bool:

    refresh_sessions = database["refresh_sessions"]

    refresh_sessions_document = create_refresh_session_document(
        session_id=session_id,
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
        revoked_at=revoked_at or None,
        created_at=created_at,
    )

    result = await refresh_sessions.insert_one(refresh_sessions_document)

    return result.acknowledged


async def get_refresh_session_by_token_hash(
    database: AsyncDatabase,
    token_hash: str,
) -> dict[str, object] | None:
    refresh_sessions = database["refresh_sessions"]

    result = await refresh_sessions.find_one(
        {"token_hash": token_hash},
        {"_id": 0},
    )

    return result


async def get_refresh_session_by_session_id(
    database: AsyncDatabase,
    session_id: str,
) -> dict[str, object] | None:
    refresh_sessions = database["refresh_sessions"]

    result = await refresh_sessions.find_one(
        {"session_id": session_id},
        {"_id": 0},
    )

    return result


async def revoke_refresh_session(
    database: AsyncDatabase,
    session_id: str,
) -> bool:
    refresh_sessions = database["refresh_sessions"]

    now = datetime.now(timezone.utc)

    result = await refresh_sessions.update_one(
        {
            "session_id": session_id,
            "revoked_at": None,
        },
        {"$set": {"revoked_at": now}},
    )

    return result.matched_count > 0

async def revoke_all_user_sessions(
    database: AsyncDatabase,
    user_id: str,     
) -> bool:
    refresh_sessions = database["refresh_sessions"]

    now = datetime.now(timezone.utc)

    result = await refresh_sessions.update_many(
            {
                "user_id": user_id,
                "revoked_at": None,
            },
            {"$set": {"revoked_at": now}},
        )

    return result.modified_count     