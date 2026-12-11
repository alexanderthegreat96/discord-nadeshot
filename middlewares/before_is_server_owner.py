from utils.discord_user import DiscordUser
from utils.discord_server import DiscordServer
from utils.guild_wrapper import GuildWrapper
from factory.EmbedFactory import EmbedFactory, DISCORD_COLOR_MAP
from discord.ext import commands
from utils.helpers import is_dm


class BeforeIsServerOwner:
    def __init__(self, ctx: commands.Context, command_data: any = None):
        self.ctx = ctx
        self.server = DiscordServer(ctx)
        self.user = DiscordUser(ctx)
        self.user_id = self.user.user_id
        self.server_id = self.server.server_id

        self.guild_wrapper: GuildWrapper = GuildWrapper(ctx.guild)

    def main(self) -> dict:
        if is_dm(self.ctx):
            error_embed = EmbedFactory.create_discord_embed(
                {
                    "title": "ISAC v2 - Server Ownership Error",
                    "description": "OOps, you triggered an error! This command cannot be run in DMs.",
                    "color": DISCORD_COLOR_MAP["red"],
                    "footer": {"text": "ISAC v2"},
                }
            )

            return {"status": False, "error": error_embed}

        if self.user_id != self.guild_wrapper.get_owner().id:
            error_embed = EmbedFactory.create_discord_embed(
                {
                    "title": "ISAC v2 - Server Ownership Error",
                    "description": "OOps, you triggered an error! You are NOT the current owner of this server.",
                    "color": DISCORD_COLOR_MAP["red"],
                    "footer": {"text": "ISAC v2"},
                }
            )

            return {"status": False, "error": error_embed}

        return {"status": True}
