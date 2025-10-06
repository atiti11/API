from piccolo.conf.apps import AppRegistry
from piccolo.engine.postgres import PostgresEngine
import os

DB = PostgresEngine(config={"dsn": os.getenv("DATABASE_URL")})

APP_REGISTRY = AppRegistry(apps=["app.db.piccolo_app"])
