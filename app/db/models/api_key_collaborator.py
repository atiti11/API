from piccolo.table import Table
from piccolo.columns import ForeignKey, Timestamp, UUID, Boolean
from piccolo.columns.defaults.timestamp import TimestampNow
from piccolo.columns.defaults.uuid import UUID4
from app.db.models.api_key import APIKey
from app.db.models.collaborator import Collaborator


class APIKeyCollaborator(Table, tablename="api_key_collaborators"):
    id = UUID(primary_key=True, default=UUID4())
    api_key = ForeignKey(APIKey, null=False, index=True)
    collaborator = ForeignKey(
        Collaborator,
        null=False,
        index=True,
    )
    is_active = Boolean(default=True, null=False)
    created_at = Timestamp(default=TimestampNow(), null=False, timezone=False)
