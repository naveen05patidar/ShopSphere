
from datetime import datetime, timezone

from pymongo.asynchronous.database import AsyncDatabase

from app.models.credential import create_credential_document


async def create_credential(
    database: AsyncDatabase,
    user_id: str,
    email: str | None,
    phone: str | None,
    password_hash: str,
    roles: list[str],
    is_active: bool = True,
) -> bool:
    credentials = database["credentials"]

    credential_document = create_credential_document(
        user_id=user_id,
        email=email,
        phone=phone,
        password_hash=password_hash,
        roles=roles,
        is_active=is_active,
    )

    result = await credentials.insert_one(credential_document)

    return result.acknowledged


async def get_credential_by_email(
    database: AsyncDatabase,
    email: str,
) -> dict[str, object] | None:
    credentials = database["credentials"]

    result = await credentials.find_one(
        {"email": email},
        {"_id": 0},
    )

    return result


async def get_credential_by_phone(
    database: AsyncDatabase,
    phone: str,
) -> dict[str, object] | None:
    credentials = database["credentials"]

    result = await credentials.find_one(
        {"phone": phone},
        {"_id": 0},
    )

    return result


async def get_credential_by_user_id(
    database: AsyncDatabase,
    user_id: str,
) -> dict[str, object] | None:
    credentials = database["credentials"]

    result = await credentials.find_one(
        {"user_id": user_id},
        {"_id": 0},
    )

    return result


async def update_credential(
    database: AsyncDatabase,
    user_id: str,
    update_data: dict[str, object],
) -> bool:
    credentials = database["credentials"]

    update_data["updated_at"] = datetime.now(timezone.utc)

    result = await credentials.update_one(
        {"user_id": user_id},
        {"$set": update_data},
    )

    return result.matched_count > 0
