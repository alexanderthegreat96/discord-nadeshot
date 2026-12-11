from masoniteorm.models import Model
from masoniteorm.relationships import belongs_to


class BannedUser(Model):
    __table__ = "banned_users"
    __fillable__ = [
        "discord_user_id",
        "reason",
        "author_id",
        "expires_at",
        "is_permanent",
    ]

    @belongs_to("discord_user_id", "discord_user_id")
    def server_owner(self):
        """
        Relationship with the DiscordUser model representing the user that got banned
        """
        from models.DiscordUser import DiscordUser

        return DiscordUser
