from masoniteorm.models import Model


class Staff(Model):
    __table__ = "staff"
    __casts__ = {
        "discord_user_id": "int",
    }
    __fillable__ = ["discord_user_id", "type", "platform"]
