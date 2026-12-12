from typing import Optional
from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext import commands

class BeforeExample:
    def __init__(self, ctx: commands.Context, command_data: Optional[dict] = None) -> None:
        self.ctx: commands.Context = ctx
        self.server: GuildWrapper = GuildWrapper(ctx.guild)
        self.user: UserWrapper = UserWrapper(ctx.author)
        self.command_data: Optional[dict] = command_data
        self.user_id = self.user.get_user_id()
        self.server_id = self.server.get_guild_id()

    def main(self) -> dict:
        # Add your middleware logic here
        # Embeds are also fine
        # so instead of a returning a message string
        # you can return the embed instance
        if 3 > 4:  # Replace with actual condition
            return {'status': False, 'error': 'Some random error'}
        else:
            return {'status': True, 'message': 'It is all fine'}
    