from datetime import datetime, timezone
from typing import Any


def create_refresh_session_document(
    session_id: str,
    user_id: str,
    token_hash: str,
    expires_at: datetime,
    revoked_at: datetime | None,
    created_at: datetime,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)

    return {
        "session_id": session_id,
        "user_id": user_id,
        "token_hash": token_hash,
        "expires_at": expires_at,
        "revoked_at": revoked_at,
        "created_at": created_at or now,
    }
