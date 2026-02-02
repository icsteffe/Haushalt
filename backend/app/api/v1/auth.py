import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...config import get_settings
from ...db.session import get_db
from ...models.user import UserCreate, UserLogin, UserResponse, AuthProvider
from ...services.auth_service import AuthService
from ...core.exceptions import UnauthorizedException, BadRequestException, ConflictException

router = APIRouter()
logger = logging.getLogger(__name__)


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AuthResponse(BaseModel):
    """Authentication response with user and tokens."""
    user: UserResponse
    tokens: TokenResponse


class RefreshRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


class OAuthRequest(BaseModel):
    """OAuth login request."""
    provider: AuthProvider
    oauth_id: str
    email: str
    display_name: str
    avatar_url: str | None = None


@router.post("/register", response_model=AuthResponse)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user with email/password."""
    auth_service = AuthService(db)

    try:
        user = await auth_service.register(user_data)
        _, access_token, refresh_token = await auth_service.login(
            user_data.email, user_data.password
        )

        return AuthResponse(
            user=UserResponse.model_validate(user),
            tokens=TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token
            )
        )
    except ConflictException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.exception("Registration failed: %s", e)
        settings = get_settings()
        detail = str(e) if settings.debug else "Registration failed. Please try again."
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail)


@router.post("/login", response_model=AuthResponse)
async def login(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """Login with email/password."""
    auth_service = AuthService(db)

    try:
        user, access_token, refresh_token = await auth_service.login(
            login_data.email, login_data.password
        )

        return AuthResponse(
            user=UserResponse.model_validate(user),
            tokens=TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token
            )
        )
    except UnauthorizedException as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=e.message)


@router.post("/oauth", response_model=AuthResponse)
async def oauth_login(
    oauth_data: OAuthRequest,
    db: AsyncSession = Depends(get_db)
):
    """Login or register via OAuth provider."""
    auth_service = AuthService(db)

    try:
        user, access_token, refresh_token = await auth_service.oauth_login(
            provider=oauth_data.provider,
            oauth_id=oauth_data.oauth_id,
            email=oauth_data.email,
            display_name=oauth_data.display_name,
            avatar_url=oauth_data.avatar_url
        )

        return AuthResponse(
            user=UserResponse.model_validate(user),
            tokens=TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token
            )
        )
    except ConflictException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(
    refresh_data: RefreshRequest,
    db: AsyncSession = Depends(get_db)
):
    """Refresh access and refresh tokens."""
    auth_service = AuthService(db)

    try:
        access_token, refresh_token = await auth_service.refresh_tokens(
            refresh_data.refresh_token
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token
        )
    except UnauthorizedException as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=e.message)
