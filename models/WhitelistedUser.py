from masoniteorm.models import Model


class WhitelistedUser(Model):
    __table__ = "whitelisted_users"
    __casts__ = {
        "discord_user_id": "int",
    }
    __fillable__ = ["discord_user_id"]
