from masoniteorm.models import Model


class DiscordLog(Model):
    __table__ = "discord_logs"
    __casts__ = {
        "discord_user_id": "int",
        "discord_server_id": "int",
        "is_cheater": "bool",
        "is_cheater_companion": "bool",
        "is_boosted": "bool",
    }
    __fillable__ = [
        "discord_user_id",
        "discord_user_name",
        "discord_server_id",
        "discord_server_name",
        "command",
        "platform",
        "query_text",
        "username",
        "identifier",
        "is_cheater",
        "is_boosted",
        "is_cheater_companion",
        "general_text",
    ]

    @staticmethod
    def countProfileSearches(identifier: str, platform_str: str = "uplay"):
        platforms = {
            "uplay": "uplay",
            "pc": "uplay",
            "psn": "psm",
            "xbl": "xbl",
            "xbox": "xbl",
        }
        return (
            DiscordLog.where("identifier", "=", identifier)
            .where("platform", "=", platforms[platform_str])
            .count()
        )
