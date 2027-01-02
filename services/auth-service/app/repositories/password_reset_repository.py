from datetime import datetime, timezone

from pymongo.asynchronous.database import AsyncDatabase

from app.models.password_reset_token import create_password_reset_token_document


async def create_password_reset_token(
    database: AsyncDatabase,
    token_hash: str,
    user_id: str,
    expires_at: datetime,
) -> bool:
    password_reset_tokens = database["password_reset_tokens"]

    password_reset_tokens_document = create_password_reset_token_document(
        token_hash=token_hash,
        user_id=user_id,
        expires_at=expires_at,
        used_at=None,
    )

    result = await password_reset_tokens.insert_one(password_reset_tokens_document)

    return result.acknowledged


async def get_password_reset_token_by_hash(
    database: AsyncDatabase,
    token_hash: str,
) -> dict[str, object] | None:

    password_reset_tokens = database["password_reset_tokens"]

    result = await password_reset_tokens.find_one(
        {"token_hash": token_hash}, {"_id": 0}
    )

    return result


async def mark_password_reset_token_used(
    database: AsyncDatabase, token_hash: str
) -> bool:
    password_reset_tokens = database["password_reset_tokens"]

    now = datetime.now(timezone.utc)

    result = await password_reset_tokens.update_one(
        {"token_hash": token_hash, "used_at": None}, {"$set": {"used_at": now}}
    )

    return result.matched_count > 0


async def delete_user_password_reset_tokens(
    database: AsyncDatabase,
    user_id: str,
) -> int:

    password_reset_tokens = database["password_reset_tokens"]

    result = await password_reset_tokens.delete_many({"user_id": user_id})

    return result.deleted_count
