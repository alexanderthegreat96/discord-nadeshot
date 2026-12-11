from masoniteorm.connections import ConnectionResolver
from core.Config import Config
from core.EnvParser import EnvParser

env: EnvParser = Config().env()

mysql_host: str = env.get("MYSQL_HOST", "string", "localhost")
mysql_port: int = env.get("MYSQL_PORT", "int", 3306)
mysql_user: str = env.get("MYSQL_USER", "string", "user")
mysql_pass: str = env.get("MYSQL_PASS", "string", "pass")
mysql_db: str = env.get("MYSQL_DB", "string", "my-db")

DATABASES = {
    "default": "mysql",
    "mysql": {
        "host": mysql_host,
        "driver": "mysql",
        "database": mysql_db,
        "user": mysql_user,
        "password": mysql_pass,
        "port": mysql_port,
        "log_queries": False,
        "options": {
            #
        },
    },
}

DB = ConnectionResolver().set_connection_details(DATABASES)
