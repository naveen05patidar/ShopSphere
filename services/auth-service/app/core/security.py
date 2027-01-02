from pwdlib import PasswordHash

from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.rsa import (
    RSAPrivateKey,
    RSAPublicKey,
)

import jwt
import uuid

from datetime import datetime, timezone, timedelta

from app.core.config import settings


from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidTokenError as PyJWTInvalidTokenError,
)

from app.core.exceptions import (
    InvalidTokenError,
    TokenExpiredError,
)

import secrets
import hashlib


# Password hashing

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    hashed_password = password_hasher.hash(password)
    return hashed_password


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:
    return password_hasher.verify(password, hashed_password)


# Load keys file


def load_private_key() -> RSAPrivateKey:
    private_key_path = Path(settings.JWT_PRIVATE_KEY_PATH)

    with private_key_path.open("rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
        )

    if not isinstance(private_key, RSAPrivateKey):
        raise TypeError("Invalid RSA private key")

    return private_key


def load_public_key() -> RSAPublicKey:
    public_key_path = Path(settings.JWT_PUBLIC_KEY_PATH)

    with public_key_path.open("rb") as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(),
        )

    if not isinstance(public_key, RSAPublicKey):
        raise TypeError("Invalid RSA public key")

    return public_key


# JWT token


def create_access_token(
    user_id: str,
    roles: list[str],
) -> str:
    private_key = load_private_key()

    current_time = datetime.now(timezone.utc)

    expiry_time = current_time + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": user_id,
        "roles": roles,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": current_time,
        "exp": expiry_time,
        "jti": str(uuid.uuid4()),
        "type": "access",
    }

    encoded_token = jwt.encode(
        payload,
        private_key,
        algorithm=settings.JWT_ALGORITHM,
    )

    return encoded_token


def verify_access_token(encoded: str) -> dict:
    public_key = load_public_key()

    try:
        payload = jwt.decode(
            encoded,
            public_key,
            algorithms=[settings.JWT_ALGORITHM],
            issuer=settings.JWT_ISSUER,
            audience=settings.JWT_AUDIENCE,
            options={
                "require": [
                    "sub",
                    "roles",
                    "iss",
                    "aud",
                    "iat",
                    "exp",
                    "jti",
                    "type",
                ]
            },
        )

        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type")

        return payload

    except ExpiredSignatureError as exc:
        raise TokenExpiredError("Access token has expired") from exc

    except PyJWTInvalidTokenError as exc:
        raise InvalidTokenError("Invalid access token") from exc


def create_refresh_token() -> str:
    return secrets.token_urlsafe(64)


def hash_refresh_token(refresh_token: str) -> str:
    return hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()
