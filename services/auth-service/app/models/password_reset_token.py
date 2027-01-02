from datetime import datetime, timezone
from typing import Any


def create_password_reset_token_document(
    token_hash: str,
    user_id: str,
    expires_at: datetime,
    used_at: datetime | None,
    created_at: datetime,
) -> dict[str, Any]:

    now = datetime.now(timezone.utc)

    return {
        "token_hash": token_hash,
        "user_id": user_id,
        "expires_at": expires_at,
        "used_at": used_at,
        "created_at": created_at | now,
    }
