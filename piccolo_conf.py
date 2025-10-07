from piccolo.conf.apps import AppRegistry
from piccolo.engine.postgres import PostgresEngine
from dotenv import load_dotenv
import os

load_dotenv()

DB = PostgresEngine(config={"dsn": os.getenv("DATABASE_URL")})

APP_REGISTRY = AppRegistry(apps=["app.db.piccolo_app"])
