from typing import Optional, List
from uuid import UUID
from app.db.models import Collaborator


async def create_collaborator(name: str, email: str) -> Collaborator:
    """Create a new collaborator"""
    collaborator = Collaborator(name=name, email=email)
    await collaborator.save()
    return collaborator


async def get_collaborator_by_id(collaborator_id: UUID) -> Optional[Collaborator]:
    """Get collaborator by ID"""
    return (
        await Collaborator.objects().where(Collaborator.id == collaborator_id).first()
    )


async def get_collaborator_by_email(email: str) -> Optional[Collaborator]:
    """Get collaborator by email"""
    return await Collaborator.objects().where(Collaborator.email == email).first()


async def get_all_collaborators(skip: int = 0, limit: int = 100) -> List[Collaborator]:
    """Get all collaborators with pagination"""
    return await Collaborator.objects().offset(skip).limit(limit)


async def search_collaborators(
    query: str, skip: int = 0, limit: int = 100
) -> List[Collaborator]:
    """Search collaborators by name or email"""
    return (
        await Collaborator.objects()
        .where(
            (Collaborator.name.like(f"%{query}%"))
            | (Collaborator.email.like(f"%{query}%"))
        )
        .offset(skip)
        .limit(limit)
    )


async def update_collaborator(
    collaborator_id: UUID, name: Optional[str] = None, email: Optional[str] = None
) -> Collaborator:
    """Update collaborator"""
    collaborator = await get_collaborator_by_id(collaborator_id)
    if not collaborator:
        raise ValueError("Collaborator not found")

    if name is not None:
        collaborator.name = name
    if email is not None:
        collaborator.email = email

    await collaborator.save()
    return collaborator


async def delete_collaborator(collaborator_id: UUID) -> bool:
    """Delete collaborator"""
    result = await Collaborator.delete().where(Collaborator.id == collaborator_id)
    return result > 0


async def count_collaborators() -> int:
    """Count total collaborators"""
    return await Collaborator.count()
