from masoniteorm.models import Model


class JoinedServer(Model):
    __table__ = "joined_servers"
    __casts__ = {
        "bot_variant": "string",
        "discord_server_id": "int",
        "join_date": "date",
    }
    __fillable__ = ["bot_variant", "discord_server_id", "join_date"]
