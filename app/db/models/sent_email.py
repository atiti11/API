from piccolo.table import Table
from piccolo.columns import ForeignKey, Text, Boolean, Timestamp, UUID
from piccolo.columns.defaults.timestamp import TimestampNow
from piccolo.columns.defaults.uuid import UUID4
from app.db.models.api_key import APIKey
from app.db.models.customer import Customer
from app.db.models.collaborator import Collaborator


class SentEmail(Table, tablename="sent_emails"):
    id = UUID(primary_key=True, default=UUID4())
    api_key = ForeignKey(APIKey, null=False, index=True)
    customer = ForeignKey(Customer, null=True, index=True)
    collaborator = ForeignKey(Collaborator, null=True, index=True)
    subject = Text(null=False)
    message = Text(null=False)
    success = Boolean(null=False)
    sent_at = Timestamp(default=TimestampNow(), null=False, index=True, timezone=False)
