from masoniteorm.models import Model


class WhitelistedServer(Model):
    __table__ = "whitelisted_servers"
    __casts__ = {
        "discord_server_id": "int",
    }
    __fillable__ = ["discord_server_id"]
