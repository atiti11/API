# API

This is repository for the API endpoints provided by anna kmentova.

Create fastapi API prompt:

# ============================================================================

# UPDATE: app/db/models/api_key.py

# ============================================================================

from piccolo.table import Table
from piccolo.columns import Varchar, Boolean, DateTime, UUID
from piccolo.columns.defaults.timestamp import TimestampNow
from piccolo.columns.defaults.uuid import UUID4

class APIKey(Table, tablename="api_keys"):
id = UUID(primary_key=True, default=UUID4())
key = Varchar(length=64, unique=True, null=False, index=True)
name = Varchar(length=255, null=False)
web = Varchar(length=500, null=True) # ← ADD THIS LINE
is_active = Boolean(default=True, null=False, index=True)
created_at = DateTime(timezone=True, default=TimestampNow(), null=False)
updated_at = DateTime(timezone=True, default=TimestampNow(), auto_update=TimestampNow(), null=False)

# ============================================================================

# UPDATE: app/db/crud/api_key.py

# ============================================================================

from typing import Optional, List
from uuid import UUID
from app.db.models import APIKey

async def create_api_key(
key: str,
name: str,
web: Optional[str] = None, # ← ADD THIS PARAMETER
is_active: bool = True
) -> APIKey:
"""Create a new API key"""
api_key = APIKey(
key=key,
name=name,
web=web, # ← ADD THIS FIELD
is_active=is_active
)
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
web: Optional[str] = None, # ← ADD THIS PARAMETER
is_active: Optional[bool] = None
) -> Optional[APIKey]:
"""Update API key"""
api_key = await get_api_key_by_id(api_key_id)
if not api_key:
return None

    if name is not None:
        api_key.name = name
    if web is not None:  # ← ADD THIS BLOCK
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

# ============================================================================

# UPDATE: docs/sql/schema.sql

# ============================================================================

"""
-- Table for API keys
CREATE TABLE api_keys (
id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
key VARCHAR(64) UNIQUE NOT NULL,
name VARCHAR(255) NOT NULL,
web VARCHAR(500), -- ← ADD THIS LINE
is_active BOOLEAN DEFAULT true NOT NULL,
created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL,
updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL
);

-- Create indexes for better performance
CREATE INDEX idx_api_keys_key ON api_keys(key);
CREATE INDEX idx_api_keys_is_active ON api_keys(is_active);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
NEW.updated_at = now();
RETURN NEW;
END;

$$
language 'plpgsql';

-- Trigger to auto-update updated_at
CREATE TRIGGER update_api_keys_updated_at BEFORE UPDATE ON api_keys
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
"""


# ============================================================================
# OPTIONAL: Add Pydantic schemas if you want API endpoints for API keys
# CREATE: app/schemas/api_key.py
# ============================================================================
from pydantic import BaseModel, UUID4
from typing import Optional
from datetime import datetime

class APIKeyCreate(BaseModel):
    key: str
    name: str
    web: Optional[str] = None  # ← ADD THIS
    is_active: bool = True

class APIKeyUpdate(BaseModel):
    name: Optional[str] = None
    web: Optional[str] = None  # ← ADD THIS
    is_active: Optional[bool] = None

class APIKeyResponse(BaseModel):
    id: UUID4
    key: str
    name: str
    web: Optional[str]  # ← ADD THIS
    is_active: bool
    created_at: datetime
    updated_at: datetime


# ============================================================================
# GENERATE MIGRATION AFTER MAKING THESE CHANGES
# ============================================================================
"""
After updating the model, run:

1. Generate migration:
   piccolo migrations new db --auto

2. Review the generated migration file in:
   app/db/piccolo_migrations/

3. Apply the migration:
   piccolo migrations forwards db

This will add the 'web' column to your existing table without losing data.
"""


# ============================================================================
# OPTIONAL: Update scripts/generate_api_key.py if you have it
# ============================================================================
import secrets
import os
from app.db.crud import create_api_key
from dotenv import load_dotenv

load_dotenv()

async def generate_api_key(name: str, web: str = None):  # ← ADD WEB PARAMETER
    """Generate a new API key and store it in the database"""

    # Generate a secure random API key
    api_key = secrets.token_urlsafe(32)

    # Insert into database
    key_obj = await create_api_key(
        key=api_key,
        name=name,
        web=web,  # ← ADD THIS
        is_active=True
    )

    print(f"API Key generated for '{name}':")
    if web:
        print(f"Website: {web}")
    print(f"Key: {api_key}")
    print("\nKeep this key secure! It won't be shown again.")

    return api_key

if __name_
$$
