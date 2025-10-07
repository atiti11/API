from piccolo.table import Table
from piccolo.columns import Varchar, Timestamp, UUID
from piccolo.columns.defaults.timestamp import TimestampNow
from piccolo.columns.defaults.uuid import UUID4
from datetime import datetime


class Customer(Table, tablename="customers"):
    id = UUID(primary_key=True, default=UUID4())
    name = Varchar(length=255, null=True)
    email = Varchar(length=255, null=False, index=True)
    phone = Varchar(length=50, null=True)
    time_to_contact = Varchar(length=100, null=True)
    created_at = Timestamp(default=TimestampNow(), null=False, timezone=False)
    updated_at = Timestamp(
        default=TimestampNow(), auto_update=datetime.now, null=False, timezone=False
    )
