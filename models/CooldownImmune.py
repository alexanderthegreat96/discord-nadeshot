from masoniteorm.models import Model
from masoniteorm.relationships import belongs_to


class CooldownImmune(Model):
    __table__ = "cooldown_immune"
    __casts__ = {"discord_user_id": "int"}
    __fillable__ = ["discord_user_id"]

    @belongs_to("discord_user_id", "discord_user_id")
    def discord_user(self):
        from models.DiscordUser import DiscordUser

        return DiscordUser
