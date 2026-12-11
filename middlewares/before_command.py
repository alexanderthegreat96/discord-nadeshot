from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext.commands import Context
from core.Config import Config
from core.EnvParser import EnvParser
import discord


class BeforeCommand:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx

        self.command_data: dict = command_data
        self.config: Config = Config()

    def main(self):
        """
        Middleware that showcases what a command does using a Discord embed.
        Returns a dictionary containing status and the constructed embed.
        """
        # Gather necessary information about the command execution context
        full_username = self.user.get_full_username()
        server_name = self.server.get_guild_name()
        command_name = self.command_data["name"]
        command_description = self.command_data["description"]

        # Create an embed to showcase command execution details
        embed = discord.Embed(
            title=f"Executing Command: {command_name}",
            description=f"**{command_description}**",
            color=discord.Color.blue(),  # Choose a color to match your theme
        )
        embed.set_author(name="ISAC v2")
        embed.add_field(name="User", value=full_username, inline=True)
        embed.add_field(name="Server", value=server_name, inline=True)
        embed.set_footer(text="ISAC v2")

        # Return the status along with the embed and context message
        return {"status": True, "message": embed}
