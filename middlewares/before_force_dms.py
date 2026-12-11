from utils.discord_user import DiscordUser
from utils.discord_server import DiscordServer
from discord.ext import commands
from utils.helpers import is_dm


class BeforeForceDms:
    def __init__(self, ctx: commands.Context, command_data: any = None):
        self.ctx = ctx
        self.server = DiscordServer(ctx)
        self.user = DiscordUser(ctx)
        self.user_id = self.user.user_id
        self.server_id = self.server.server_id

    def main(self) -> dict:
        if not is_dm(self.ctx):
            return {"status": False, "error": "This command can only be run in DMs."}
        return {"status": True}
