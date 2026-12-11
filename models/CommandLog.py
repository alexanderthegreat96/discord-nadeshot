from masoniteorm.models import Model
from masoniteorm.relationships import belongs_to


class CommandLog(Model):
    __table__ = "command_logs"
    __casts__ = {"discord_user_id": "int", "discord_server_id": "int"}
    __fillable__ = [
        "bot_variant",
        "discord_user_id",
        "discord_server_id",
        "message",
        "command_data",
    ]
