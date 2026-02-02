import asyncio
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .session import AsyncSessionLocal, engine
from .base import Base
from ..models.chore import PrebuiltChoreORM, ChoreCategory, ChoreFrequency

# Prebuilt chores data
PREBUILT_CHORES = [
    # Cleaning
    {"name": "Vacuuming", "icon": "vacuum", "category": ChoreCategory.CLEANING.value, "suggested_points": 15, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Vacuum all floors and carpets"},
    {"name": "Mopping", "icon": "mop", "category": ChoreCategory.CLEANING.value, "suggested_points": 15, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Mop all hard floors"},
    {"name": "Dusting", "icon": "dust", "category": ChoreCategory.CLEANING.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Dust furniture and surfaces"},
    {"name": "Clean Bathroom", "icon": "bathroom", "category": ChoreCategory.CLEANING.value, "suggested_points": 20, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Clean toilet, sink, and shower/tub"},
    {"name": "Clean Windows", "icon": "window", "category": ChoreCategory.CLEANING.value, "suggested_points": 15, "suggested_frequency": ChoreFrequency.MONTHLY.value, "description": "Clean all windows inside and out"},

    # Kitchen
    {"name": "Wash Dishes", "icon": "dishes", "category": ChoreCategory.KITCHEN.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Wash and dry all dishes"},
    {"name": "Take Out Trash", "icon": "trash", "category": ChoreCategory.KITCHEN.value, "suggested_points": 5, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Empty trash bins and take to curb if needed"},
    {"name": "Clean Fridge", "icon": "fridge", "category": ChoreCategory.KITCHEN.value, "suggested_points": 15, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Clean out expired items and wipe shelves"},
    {"name": "Wipe Counters", "icon": "counter", "category": ChoreCategory.KITCHEN.value, "suggested_points": 5, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Wipe down kitchen counters"},
    {"name": "Empty Dishwasher", "icon": "dishwasher", "category": ChoreCategory.KITCHEN.value, "suggested_points": 5, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Unload clean dishes from dishwasher"},

    # Laundry
    {"name": "Do Laundry", "icon": "laundry", "category": ChoreCategory.LAUNDRY.value, "suggested_points": 15, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Wash, dry, and put away laundry"},
    {"name": "Fold Clothes", "icon": "fold", "category": ChoreCategory.LAUNDRY.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Fold clean laundry"},
    {"name": "Iron Clothes", "icon": "iron", "category": ChoreCategory.LAUNDRY.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Iron wrinkled clothes"},

    # Outdoor
    {"name": "Mow Lawn", "icon": "lawn", "category": ChoreCategory.OUTDOOR.value, "suggested_points": 25, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Mow the lawn"},
    {"name": "Water Plants", "icon": "water", "category": ChoreCategory.OUTDOOR.value, "suggested_points": 5, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Water indoor and outdoor plants"},
    {"name": "Rake Leaves", "icon": "rake", "category": ChoreCategory.OUTDOOR.value, "suggested_points": 20, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Rake leaves in the yard"},
    {"name": "Shovel Snow", "icon": "snow", "category": ChoreCategory.OUTDOOR.value, "suggested_points": 25, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Shovel snow from driveway and walkways"},

    # Pets
    {"name": "Feed Pets", "icon": "pet-food", "category": ChoreCategory.PETS.value, "suggested_points": 5, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Feed all pets"},
    {"name": "Walk Dog", "icon": "dog-walk", "category": ChoreCategory.PETS.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Take the dog for a walk"},
    {"name": "Clean Litter Box", "icon": "litter", "category": ChoreCategory.PETS.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Clean the cat litter box"},

    # General
    {"name": "Make Bed", "icon": "bed", "category": ChoreCategory.GENERAL.value, "suggested_points": 5, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Make your bed"},
    {"name": "Tidy Room", "icon": "tidy", "category": ChoreCategory.GENERAL.value, "suggested_points": 10, "suggested_frequency": ChoreFrequency.DAILY.value, "description": "Tidy up your room"},
    {"name": "Grocery Shopping", "icon": "grocery", "category": ChoreCategory.GENERAL.value, "suggested_points": 20, "suggested_frequency": ChoreFrequency.WEEKLY.value, "description": "Go grocery shopping"},
]


async def init_db() -> None:
    """Initialize database and seed prebuilt chores."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        await seed_prebuilt_chores(session)


async def seed_prebuilt_chores(db: AsyncSession) -> None:
    """Seed prebuilt chores if they don't exist."""
    result = await db.execute(select(PrebuiltChoreORM).limit(1))
    existing = result.scalar_one_or_none()

    if existing:
        return  # Already seeded

    for chore_data in PREBUILT_CHORES:
        chore = PrebuiltChoreORM(
            id=uuid4(),
            **chore_data
        )
        db.add(chore)

    await db.commit()


if __name__ == "__main__":
    asyncio.run(init_db())
