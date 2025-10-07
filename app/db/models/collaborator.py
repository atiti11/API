from piccolo.table import Table
from piccolo.columns import Varchar, Timestamp, UUID
from piccolo.columns.defaults.timestamp import TimestampNow
from piccolo.columns.defaults.uuid import UUID4
from datetime import datetime


class Collaborator(Table, tablename="collaborators"):
    id = UUID(primary_key=True, default=UUID4())
    name = Varchar(length=255, null=False)
    email = Varchar(length=255, null=False, index=True)
    created_at = Timestamp(default=TimestampNow(), null=False, timezone=False)
    updated_at = Timestamp(
        default=TimestampNow(), auto_update=datetime.now, null=False, timezone=False
    )
