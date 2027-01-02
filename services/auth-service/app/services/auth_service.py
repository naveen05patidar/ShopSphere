from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError
import httpx

import uuid

from datetime import datetime, timezone, timedelta

from app.core.config import settings

from app.schemas.auth import RegisterRequest, LoginRequest

from app.repositories.credential_repository import (
    create_credential,
    get_credential_by_email,
    get_credential_by_phone,
)

from app.clients.user_service_client import create_user_profile

from app.core.security import hash_password
from app.core.exceptions import (
    AuthServiceError,
    UserAlreadyExistsError,
    AuthenticationError,
    AccountDisabledError,
)

from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
)

from app.repositories.refresh_session_repository import create_refresh_session

from app.schemas import TokenResponse


async def register_user(
    database: AsyncDatabase,
    register_data: RegisterRequest,
    http_client: httpx.AsyncClient,
) -> dict[str, object]:

    email = register_data.email
    phone = register_data.phone
    password = register_data.password

    # 1. Check whether at least one identity is provided
    if not email and not phone:
        raise AuthServiceError("Email or phone is required")

    # 2. Check existing email
    if email:
        email_check = await get_credential_by_email(
            database=database,
            email=email,
        )

        if email_check:
            raise UserAlreadyExistsError("Email is already registered")

    # 3. Check existing phone
    if phone:
        phone_check = await get_credential_by_phone(
            database=database,
            phone=phone,
        )

        if phone_check:
            raise UserAlreadyExistsError("Phone number is already registered")

    # 4. Hash password
    hashed_password = hash_password(password=password)

    # 5. Create profile in User Service
    user_data = await create_user_profile(
        client=http_client,
        email=email,
        phone=phone,
    )

    user_id = user_data["user_id"]

    # 6. Save credentials in Auth DB
    try:
        credential_created = await create_credential(
            database=database,
            user_id=user_id,
            email=email,
            phone=phone,
            password_hash=hashed_password,
            roles=["customer"],
            is_active=True,
        )

    except DuplicateKeyError as exc:
        raise UserAlreadyExistsError("Email or phone is already registered") from exc

    if not credential_created:
        raise AuthServiceError("Unable to create user credentials")

    return {
        "user_id": user_id,
        "message": "User registered successfully",
    }


async def login_user(
    database: AsyncDatabase,
    login_data: LoginRequest,
) -> TokenResponse:

    email = login_data.email
    phone = login_data.phone
    password = login_data.password

    # 1. Validate login identity
    if bool(email) == bool(phone):
        raise AuthServiceError("Provide either email or phone")

    # 2. Find credential
    if email:
        credential = await get_credential_by_email(
            database=database,
            email=email,
        )
    else:
        credential = await get_credential_by_phone(
            database=database,
            phone=phone,
        )

    # 3. Validate credentials
    if not credential:
        raise AuthenticationError("Invalid email/phone or password")

    # 4. Check account status
    if not credential["is_active"]:
        raise AccountDisabledError("Account is disabled")

    # 5. Verify password
    if not verify_password(
        password,
        credential["password_hash"],
    ):
        raise AuthenticationError("Invalid email/phone or password")

    # 6. Generate access token
    access_token = create_access_token(
        user_id=credential["user_id"],
        roles=credential["roles"],
    )

    # 7. Generate refresh token
    refresh_token = create_refresh_token()

    refresh_token_hash = hash_refresh_token(refresh_token)

    # 8. Create refresh session
    now = datetime.now(timezone.utc)

    session_id = str(uuid.uuid4())

    expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    session_created = await create_refresh_session(
        database=database,
        session_id=session_id,
        user_id=credential["user_id"],
        token_hash=refresh_token_hash,
        expires_at=expires_at,
        revoked_at=None,
        created_at=now,
    )

    if not session_created:
        raise AuthServiceError("Unable to create refresh session")

    # 9. Return tokens
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
