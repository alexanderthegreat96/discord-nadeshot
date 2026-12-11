from masoniteorm.models import Model
from masoniteorm.relationships import has_one, belongs_to


class BannedServer(Model):
    __table__ = "banned_servers"
    __fillable__ = [
        "discord_server_id",
        "reason",
        "author_id",
        "expires_at",
        "is_permanent",
    ]

    @belongs_to("discord_server_id", "discord_server_id")
    def discord_server(self):
        """
        Relationship with the DiscordServer model representing the server entity.
        """
        from models.DiscordServer import DiscordServer

        return DiscordServer
