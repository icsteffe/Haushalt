from datetime import datetime, timedelta
from typing import Optional, Any
from uuid import UUID

import bcrypt
from jose import JWTError, jwt

from ..config import get_settings

settings = get_settings()

# Use bcrypt directly instead of passlib to avoid passlib+bcrypt 4.0+ compatibility
# bug that incorrectly raises "72 bytes" error even for short passwords like "123456".


def _to_bcrypt_bytes(password: str) -> bytes:
    """Encode password for bcrypt, truncating to 72 bytes if needed."""
    encoded = password.encode("utf-8")
    return encoded[:72] if len(encoded) > 72 else encoded


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(
        _to_bcrypt_bytes(plain_password),
        hashed_password.encode("utf-8"),
    )


def get_password_hash(password: str) -> str:
    """Generate password hash."""
    return bcrypt.hashpw(
        _to_bcrypt_bytes(password),
        bcrypt.gensalt(),
    ).decode("utf-8")


def create_access_token(
    subject: UUID | str,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[dict[str, Any]] = None
) -> str:
    """Create a JWT access token."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "access",
    }

    if additional_claims:
        to_encode.update(additional_claims)

    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(
    subject: UUID | str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create a JWT refresh token."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "refresh",
    }

    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> Optional[dict[str, Any]]:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


class TokenPayload:
    """Token payload data."""

    def __init__(self, payload: dict[str, Any]):
        self.sub: str = payload.get("sub", "")
        self.exp: datetime = datetime.fromtimestamp(payload.get("exp", 0))
        self.type: str = payload.get("type", "")
        self.household_id: Optional[str] = payload.get("household_id")

    @property
    def user_id(self) -> UUID:
        """Get user ID from subject."""
        return UUID(self.sub)

    @property
    def is_expired(self) -> bool:
        """Check if token is expired."""
        return datetime.utcnow() > self.exp
