from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class BaseService(ABC, Generic[T]):
    """Abstract base service class for CRUD operations."""

    def __init__(self, db: AsyncSession):
        """Initialize service with database session."""
        self.db = db

    @abstractmethod
    async def get_by_id(self, id: UUID) -> Optional[T]:
        """Get a single entity by ID."""
        pass

    @abstractmethod
    async def create(self, data: dict[str, Any]) -> T:
        """Create a new entity."""
        pass

    @abstractmethod
    async def update(self, id: UUID, data: dict[str, Any]) -> Optional[T]:
        """Update an existing entity."""
        pass

    @abstractmethod
    async def delete(self, id: UUID) -> bool:
        """Delete an entity by ID."""
        pass

    async def commit(self) -> None:
        """Commit the current transaction."""
        await self.db.commit()

    async def refresh(self, obj: T) -> T:
        """Refresh an object from the database."""
        await self.db.refresh(obj)
        return obj
