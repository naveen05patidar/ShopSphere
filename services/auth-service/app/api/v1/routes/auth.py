from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    status,
)

from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import PyMongoError

from app.schemas.auth import RegisterRequest, LoginRequest
from app.services.auth_service import register_user, login_user
from app.core.exceptions import (
    UserAlreadyExistsError,
    AuthServiceError,
    UserNotFoundError,
    AuthenticationError,
    AccountDisabledError,
)

from app.schemas.token import TokenResponse


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    request: Request,
):
    database: AsyncDatabase = request.app.state.database
    http_client = request.app.state.http_client

    try:
        user = await register_user(
            database=database,
            register_data=payload,
            http_client=http_client,
        )

        return {
            "success": True,
            "message": "Registration successful",
            "data": user,
        }

    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except AuthServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed",
        ) from exc


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=TokenResponse,
)
async def login(
    payload: LoginRequest,
    request: Request,
):
    database: AsyncDatabase = request.app.state.database

    try:
        login_data = await login_user(
            database=database,
            login_data=payload,
        )

        return login_data

    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/phone or password",
        ) from exc

    except AccountDisabledError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        ) from exc

    except PyMongoError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed",
        ) from exc

    except AuthServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process login request",
        ) from exc
