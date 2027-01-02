from datetime import datetime, timezone, timedelta
from typing import Any


def create_credential_document(
    user_id: str,
    email: str | None,
    phone: str | None,
    password_hash: str,
    roles: list[str],
    is_active: bool,
    created_at: datetime,
    updated_at: datetime,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)

    return {
        "user_id": user_id,
        "email": email,
        "phone": phone,
        "password_hash": password_hash,
        "roles": roles,
        "is_active": is_active,
        "created_at": created_at or now,
        "updated_at": updated_at or now,
    }
