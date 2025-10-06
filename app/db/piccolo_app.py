import os
from piccolo.conf.apps import AppConfig
from app.db.models import APIKey, Customer, Collaborator, SentEmail, APIKeyCollaborator

CURRENT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))

APP_CONFIG = AppConfig(
    app_name="db",
    migrations_folder_path=os.path.join(CURRENT_DIRECTORY, "piccolo_migrations"),
    table_classes=[
        APIKey,
        Customer,
        Collaborator,
        SentEmail,
        APIKeyCollaborator,
    ],
    migration_dependencies=[],
    commands=[],
)
