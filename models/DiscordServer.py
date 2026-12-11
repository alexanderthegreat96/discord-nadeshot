from masoniteorm.models import Model
from masoniteorm.relationships import has_one, belongs_to


class DiscordServer(Model):
    __table__ = "discord_servers"
    __casts__ = {"discord_server_id": "int", "discord_owner_id": "int"}
    __fillable__ = ["discord_server_id", "discord_server_name", "discord_owner_id"]

    @has_one("discord_server_id", "discord_server_id")
    def joined_server(self):
        """
        Relationship with the JoinedServer model.
        """
        from models.JoinedServer import JoinedServer

        return JoinedServer

    @has_one("discord_server_id", "discord_server_id")
    def banned_server(self):
        """
        Relationship with the BannedServer model.
        """
        from models.BannedServer import BannedServer

        return BannedServer

    @belongs_to("discord_owner_id", "discord_user_id")
    def server_owner(self):
        """
        Relationship with the DiscordUser model representing the server owner.
        """
        from models.DiscordUser import DiscordUser

        return DiscordUser

    @has_one("discord_server_id", "discord_server_id")
    def whitelisted_server(self):
        """
        Relationship with the WhitelistedServer model.
        """
        from models.WhitelistedServer import WhitelistedServer

        return WhitelistedServer

    @has_one("discord_server_id", "discord_server_id")
    def subscription(self):
        """
        Relationship with the ServerSubscription model.
        """
        from models.ServerSubscription import ServerSubscription

        return ServerSubscription

    @has_one("discord_server_id", "discord_server_id")
    def left_server(self):
        """
        Relationship with the LeftServer model.
        """
        from models.LeftServer import LeftServer

        return LeftServer
