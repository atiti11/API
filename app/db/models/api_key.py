from piccolo.table import Table
from piccolo.columns import Varchar, Boolean, Timestamp, UUID
from piccolo.columns.defaults.timestamp import TimestampNow
from piccolo.columns.defaults.uuid import UUID4
from datetime import datetime


class APIKey(Table, tablename="api_keys"):
    id = UUID(primary_key=True, default=UUID4())
    key = Varchar(length=64, unique=True, null=False, index=True)
    web = Varchar(length=500, null=True)
    name = Varchar(length=255, null=False)
    is_active = Boolean(default=True, null=False, index=True)
    created_at = Timestamp(default=TimestampNow(), null=False, timezone=False)
    updated_at = Timestamp(
        default=TimestampNow(), auto_update=datetime.now, null=False, timezone=False
    )
