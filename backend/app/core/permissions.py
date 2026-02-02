from functools import wraps
from typing import Callable, Any
from uuid import UUID

from fastapi import Depends

from ..models.household import MemberRole
from .exceptions import ForbiddenException


def require_admin(func: Callable) -> Callable:
    """Decorator to require admin role for an endpoint."""
    @wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        # The current_member should be injected via dependency
        current_member = kwargs.get("current_member")
        if not current_member or current_member.role != MemberRole.ADMIN.value:
            raise ForbiddenException("Admin privileges required")
        return await func(*args, **kwargs)
    return wrapper


def check_household_access(user_id: UUID, household_id: UUID, members: list) -> bool:
    """Check if a user has access to a household."""
    return any(
        str(m.user_id) == str(user_id) and m.is_active
        for m in members
    )


def check_admin_role(user_id: UUID, household_id: UUID, members: list) -> bool:
    """Check if a user has admin role in a household."""
    return any(
        str(m.user_id) == str(user_id) and
        m.is_active and
        m.role == MemberRole.ADMIN.value
        for m in members
    )


class PermissionChecker:
    """Permission checker utility class."""

    @staticmethod
    def is_household_member(member) -> bool:
        """Check if member is active."""
        return member is not None and member.is_active

    @staticmethod
    def is_household_admin(member) -> bool:
        """Check if member is admin."""
        return (
            member is not None and
            member.is_active and
            member.role == MemberRole.ADMIN.value
        )

    @staticmethod
    def can_modify_chore(member, chore) -> bool:
        """Check if member can modify a chore."""
        return PermissionChecker.is_household_admin(member)

    @staticmethod
    def can_complete_assignment(member, assignment) -> bool:
        """Check if member can complete an assignment."""
        # Members can complete their own assignments
        return (
            PermissionChecker.is_household_member(member) and
            str(member.id) == str(assignment.member_id)
        )

    @staticmethod
    def can_manage_members(member) -> bool:
        """Check if member can manage other members."""
        return PermissionChecker.is_household_admin(member)
