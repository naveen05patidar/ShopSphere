import httpx

from app.core.config import settings
from app.core.exceptions import AuthServiceError


async def create_user_profile(
    client: httpx.AsyncClient,
    email: str | None,
    phone: str | None,
) -> dict[str, object]:

    url = f"{settings.USER_SERVICE_URL.rstrip('/')}/api/v1/users"

    payload = {"email": email, "phone": phone}

    try:
        response = await client.post(url, json=payload)

        response.raise_for_status()

        user_data = response.json()

        if not isinstance(user_data, dict):
            raise AuthServiceError("Invalid user data received")

        user_id = user_data.get("user_id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise AuthServiceError("User Service returned an invalid user_id")

        return user_data

    except httpx.TimeoutException as exc:
        raise AuthServiceError("User Service request timed out") from exc

    except httpx.HTTPStatusError as exc:
        raise AuthServiceError(
            f"User Service returned HTTP {exc.response.status_code}"
        ) from exc

    except httpx.RequestError as exc:
        raise AuthServiceError("Unable to connect to User Service") from exc

    except ValueError as exc:
        raise AuthServiceError("User Service returned invalid JSON") from exc
