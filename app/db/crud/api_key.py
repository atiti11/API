from typing import Optional, List
from uuid import UUID
from app.db.models import APIKey


async def create_api_key(
    key: str, name: str, web: Optional[str] = None, is_active: bool = True
) -> APIKey:
    """Create a new API key"""
    api_key = APIKey(key=key, name=name, web=web, is_active=is_active)
    await api_key.save()
    return api_key


async def get_api_key_by_id(api_key_id: UUID) -> Optional[APIKey]:
    """Get API key by ID"""
    return await APIKey.objects().where(APIKey.id == api_key_id).first()


async def get_api_key_by_key(key: str) -> Optional[APIKey]:
    """Get API key by key string"""
    return await APIKey.objects().where(APIKey.key == key).first()


async def get_all_api_keys(skip: int = 0, limit: int = 100) -> List[APIKey]:
    """Get all API keys with pagination"""
    return await APIKey.objects().offset(skip).limit(limit)


async def get_active_api_keys() -> List[APIKey]:
    """Get all active API keys"""
    return await APIKey.objects().where(APIKey.is_active == True)


async def update_api_key(
    api_key_id: UUID,
    name: Optional[str] = None,
    web: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> APIKey:
    """Update API key"""
    api_key = await get_api_key_by_id(api_key_id)
    if not api_key:
        raise ValueError("API key not found")

    if name is not None:
        api_key.name = name
    if web is not None:
        api_key.web = web
    if is_active is not None:
        api_key.is_active = is_active

    await api_key.save()
    return api_key


async def deactivate_api_key(api_key_id: UUID) -> bool:
    """Deactivate an API key (soft delete)"""
    api_key = await get_api_key_by_id(api_key_id)
    if not api_key:
        return False

    api_key.is_active = False
    await api_key.save()
    return True


async def delete_api_key(api_key_id: UUID) -> bool:
    """Delete API key permanently"""
    result = await APIKey.delete().where(APIKey.id == api_key_id)
    return result > 0
