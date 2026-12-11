from masoniteorm.models import Model
from masoniteorm.relationships import has_one


class DiscordProfile(Model):
    __table__ = "discord_profiles"
    __casts__ = {
        "discord_user_id": "int",
        "is_boosted": "bool",
        "is_cheater": "bool",
        "is_cheater_companion": "bool",
    }
    __fillable__ = [
        "discord_user_id",
        "registered_username",
        "identifier",
        "nickname",
        "is_boosted",
        "is_cheater",
        "is_cheater_companion",
        "platform",
    ]

    @has_one("discord_user_id", "discord_user_id")
    def banned_user(self):
        from models.BannedUser import BannedUser

        return BannedUser

    def is_banned(self):
        """Helper method to check if the user is banned."""
        return self.banned_user and self.banned_user.first() is not None
