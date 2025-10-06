from typing import Optional, List
from uuid import UUID
from app.db.models import APIKeyCollaborator, APIKey, Collaborator


async def create_api_key_collaborator(
    api_key_id: UUID, collaborator_id: UUID, is_active: bool = True
) -> APIKeyCollaborator:
    """Create a new API key-collaborator pairing"""
    pairing = APIKeyCollaborator(
        api_key_id=api_key_id, collaborator_id=collaborator_id, is_active=is_active
    )
    await pairing.save()
    return pairing


async def get_api_key_collaborator_by_id(
    pairing_id: UUID,
) -> Optional[APIKeyCollaborator]:
    """Get pairing by ID"""
    return (
        await APIKeyCollaborator.objects()
        .where(APIKeyCollaborator.id == pairing_id)
        .first()
    )


async def get_collaborators_by_api_key(
    api_key_id: UUID, active_only: bool = True
) -> List[Collaborator]:
    """Get all collaborators assigned to a specific API key"""
    query = APIKeyCollaborator.objects().where(APIKeyCollaborator.api_key == api_key_id)

    if active_only:
        query = query.where(APIKeyCollaborator.is_active == True)

    pairings = await query

    # Get the actual collaborator objects
    collaborator_ids = [p.collaborator for p in pairings]
    if not collaborator_ids:
        return []

    collaborators = await Collaborator.objects().where(
        Collaborator.id.is_in(collaborator_ids)
    )
    return collaborators


async def get_api_keys_by_collaborator(
    collaborator_id: UUID, active_only: bool = True
) -> List[APIKey]:
    """Get all API keys assigned to a specific collaborator"""
    query = APIKeyCollaborator.objects().where(
        APIKeyCollaborator.collaborator == collaborator_id
    )

    if active_only:
        query = query.where(APIKeyCollaborator.is_active == True)

    pairings = await query

    # Get the actual API key objects
    api_key_ids = [p.api_key for p in pairings]
    if not api_key_ids:
        return []

    api_keys = await APIKey.objects().where(APIKey.id.is_in(api_key_ids))
    return api_keys


async def check_pairing_exists(api_key_id: UUID, collaborator_id: UUID) -> bool:
    """Check if a pairing already exists"""
    pairing = (
        await APIKeyCollaborator.objects()
        .where(
            (APIKeyCollaborator.api_key == api_key_id)
            & (APIKeyCollaborator.collaborator == collaborator_id)
        )
        .first()
    )
    return pairing is not None


async def activate_pairing(api_key_id: UUID, collaborator_id: UUID) -> bool:
    """Activate a pairing"""
    pairing = (
        await APIKeyCollaborator.objects()
        .where(
            (APIKeyCollaborator.api_key == api_key_id)
            & (APIKeyCollaborator.collaborator == collaborator_id)
        )
        .first()
    )

    if not pairing:
        return False

    pairing.is_active = True
    await pairing.save()
    return True


async def deactivate_pairing(api_key_id: UUID, collaborator_id: UUID) -> bool:
    """Deactivate a pairing (soft delete)"""
    pairing = (
        await APIKeyCollaborator.objects()
        .where(
            (APIKeyCollaborator.api_key == api_key_id)
            & (APIKeyCollaborator.collaborator == collaborator_id)
        )
        .first()
    )

    if not pairing:
        return False

    pairing.is_active = False
    await pairing.save()
    return True


async def delete_pairing(api_key_id: UUID, collaborator_id: UUID) -> bool:
    """Delete a pairing permanently"""
    result = await APIKeyCollaborator.delete().where(
        (APIKeyCollaborator.api_key == api_key_id)
        & (APIKeyCollaborator.collaborator == collaborator_id)
    )
    return result > 0


async def get_all_pairings(skip: int = 0, limit: int = 100) -> List[APIKeyCollaborator]:
    """Get all pairings with pagination"""
    return await APIKeyCollaborator.objects().offset(skip).limit(limit)


async def count_collaborators_for_api_key(api_key_id: UUID) -> int:
    """Count how many collaborators are assigned to an API key"""
    return await APIKeyCollaborator.count().where(
        (APIKeyCollaborator.api_key == api_key_id)
        & (APIKeyCollaborator.is_active == True)
    )


async def count_api_keys_for_collaborator(collaborator_id: UUID) -> int:
    """Count how many API keys are assigned to a collaborator"""
    return await APIKeyCollaborator.count().where(
        (APIKeyCollaborator.collaborator == collaborator_id)
        & (APIKeyCollaborator.is_active == True)
    )
