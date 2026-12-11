from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from config import Settings


class Database:
    def __init__(self, config=None):
        self.config = config

    def current_settings(self):
        return self.config if self.config is not None else Settings.from_env()

    def connection_settings(self):
        return self.current_settings().connection_options()

    def database_name(self):
        return self.current_settings().database

    def get_connection(self):
        return psycopg.connect(
            **self.connection_settings(),
            dbname=self.database_name(),
            row_factory=dict_row,
        )

    def initialize(self):
        """Create the database and schema only when the database is new."""
        created = False
        settings = self.current_settings()

        with psycopg.connect(
            **self.connection_settings(),
            dbname=settings.maintenance_database,
            autocommit=True,
        ) as admin:
            exists = admin.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (self.database_name(),),
            ).fetchone()

            if not exists:
                try:
                    admin.execute(
                        sql.SQL("CREATE DATABASE {}").format(
                            sql.Identifier(self.database_name())
                        )
                    )
                    created = True
                except psycopg.errors.DuplicateDatabase:
                    # Another process created it after our existence check.
                    created = False

        # The assignment explicitly says not to modify an existing database.
        if not created:
            return False

        schema_path = Path(__file__).with_name("schema.sql")
        with self.get_connection() as conn:
            conn.execute(schema_path.read_text(encoding="utf-8"))
        return True


def get_connection():
    return Database().get_connection()


def init_db():
    return Database().initialize()
