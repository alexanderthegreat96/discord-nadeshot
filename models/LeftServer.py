from masoniteorm.models import Model


class LeftServer(Model):
    __table__ = "left_servers"
    __fillable__ = [
        "discord_server_id",
    ]
