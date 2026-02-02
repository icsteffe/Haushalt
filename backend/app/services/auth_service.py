from datetime import datetime
from typing import Optional, Tuple
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.user import UserORM, UserCreate, AuthProvider
from ..core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    TokenPayload,
)
from ..core.exceptions import UnauthorizedException, BadRequestException, ConflictException


class AuthService:
    """Service for authentication operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, user_data: UserCreate) -> UserORM:
        """Register a new user with email/password."""
        # Check if email already exists
        existing = await self._get_by_email(user_data.email)
        if existing:
            raise ConflictException("Email already registered")

        # Validate password for email registration
        if user_data.auth_provider == AuthProvider.EMAIL and not user_data.password:
            raise BadRequestException("Password is required for email registration")

        # Create user
        user = UserORM(
            email=user_data.email,
            password_hash=get_password_hash(user_data.password) if user_data.password else None,
            display_name=user_data.display_name,
            auth_provider=user_data.auth_provider.value,
            oauth_id=user_data.oauth_id,
        )

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def login(self, email: str, password: str) -> Tuple[UserORM, str, str]:
        """Login user with email/password. Returns user, access_token, refresh_token."""
        user = await self._get_by_email(email)

        if not user:
            raise UnauthorizedException("Invalid email or password")

        if user.auth_provider != AuthProvider.EMAIL.value:
            raise UnauthorizedException(
                f"This account uses {user.auth_provider} login. Please use that instead."
            )

        if not user.password_hash or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")

        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")

        # Update last login
        user.last_login_at = datetime.utcnow()
        await self.db.commit()

        # Generate tokens
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        return user, access_token, refresh_token

    async def oauth_login(
        self,
        provider: AuthProvider,
        oauth_id: str,
        email: str,
        display_name: str,
        avatar_url: Optional[str] = None
    ) -> Tuple[UserORM, str, str]:
        """Login or register via OAuth. Returns user, access_token, refresh_token."""
        # Try to find existing user by OAuth ID
        user = await self._get_by_oauth(provider, oauth_id)

        if not user:
            # Try to find by email
            user = await self._get_by_email(email)

            if user:
                # Link OAuth to existing account
                if user.auth_provider != provider.value:
                    # User exists with different auth method
                    raise ConflictException(
                        f"Email already registered with {user.auth_provider}. "
                        "Please login with that method."
                    )
                user.oauth_id = oauth_id
            else:
                # Create new user
                user = UserORM(
                    email=email,
                    display_name=display_name,
                    avatar_url=avatar_url,
                    auth_provider=provider.value,
                    oauth_id=oauth_id,
                )
                self.db.add(user)

        # Update last login
        user.last_login_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(user)

        # Generate tokens
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        return user, access_token, refresh_token

    async def refresh_tokens(self, refresh_token: str) -> Tuple[str, str]:
        """Refresh access and refresh tokens."""
        payload = decode_token(refresh_token)

        if not payload:
            raise UnauthorizedException("Invalid refresh token")

        token_data = TokenPayload(payload)

        if token_data.type != "refresh":
            raise UnauthorizedException("Invalid token type")

        if token_data.is_expired:
            raise UnauthorizedException("Refresh token expired")

        # Verify user still exists and is active
        user = await self._get_by_id(token_data.user_id)
        if not user or not user.is_active:
            raise UnauthorizedException("User not found or inactive")

        # Generate new tokens
        new_access_token = create_access_token(user.id)
        new_refresh_token = create_refresh_token(user.id)

        return new_access_token, new_refresh_token

    async def get_current_user(self, token: str) -> UserORM:
        """Get current user from access token."""
        payload = decode_token(token)

        if not payload:
            raise UnauthorizedException("Invalid access token")

        token_data = TokenPayload(payload)

        if token_data.type != "access":
            raise UnauthorizedException("Invalid token type")

        if token_data.is_expired:
            raise UnauthorizedException("Access token expired")

        user = await self._get_by_id(token_data.user_id)

        if not user:
            raise UnauthorizedException("User not found")

        if not user.is_active:
            raise UnauthorizedException("User is deactivated")

        return user

    async def _get_by_email(self, email: str) -> Optional[UserORM]:
        """Get user by email."""
        result = await self.db.execute(
            select(UserORM).where(UserORM.email == email)
        )
        return result.scalar_one_or_none()

    async def _get_by_id(self, user_id: UUID) -> Optional[UserORM]:
        """Get user by ID."""
        result = await self.db.execute(
            select(UserORM).where(UserORM.id == user_id)
        )
        return result.scalar_one_or_none()

    async def _get_by_oauth(self, provider: AuthProvider, oauth_id: str) -> Optional[UserORM]:
        """Get user by OAuth provider and ID."""
        result = await self.db.execute(
            select(UserORM).where(
                UserORM.auth_provider == provider.value,
                UserORM.oauth_id == oauth_id
            )
        )
        return result.scalar_one_or_none()
