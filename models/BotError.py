from masoniteorm.models import Model
from masoniteorm.relationships import belongs_to


class BotError(Model):
    __table__ = "bot_errors"
    __casts__ = {
        "discord_user_id": "int",
        "discord_server_id": "int",
        "channel_id": "int",
    }
    __fillable__ = [
        "bot_variant",
        "discord_user_id",
        "discord_server_id",
        "channel_id",
        "channel_name",
        "message",
        "error",
        "traceback",
    ]
