import os
from dataclasses import dataclass, field
INTERVALS = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}

@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    user: str
    password: str = field(repr=False)
    database: str = 'leitner_box'
    maintenance_database: str = 'postgres'

    @classmethod
    def from_env(cls):
        return cls(os.getenv('PGHOST', 'localhost'), int(os.getenv('PGPORT', '5432')), os.getenv('PGUSER', 'leitner'), os.getenv('PGPASSWORD', ''), os.getenv('PGDATABASE', 'leitner_box'), os.getenv('PGMAINTENANCE_DB', 'postgres'))

    def connection_options(self):
        return dict(host=self.host, port=self.port, user=self.user, password=self.password, connect_timeout=10)

def settings():
    return Settings.from_env().connection_options()

def database_name():
    return Settings.from_env().database
