from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext.commands import Context
from core.Config import Config
from models.BotSettings import BotSettings
from utils.server_info import ServerInfo
import discord


class BeforeServerAge:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx

        self.config: Config = Config()
        self.server_info: ServerInfo = ServerInfo(self.server.get_guild_id())

    def main(self):
        """
        Checks if the server meets the whitelist and age requirements.
        Returns a dictionary with status and, if applicable, an error message and Discord embed.
        """
        # Only perform checks for servers with a valid guild ID
        if self.server.get_guild_id() != 0:
            # Check if the server is not whitelisted
            if not self.server_info.is_whitelisted_server():
                min_server_age: int = BotSettings.get_minimum_server_age()
                # Check if the server's age is less than the minimum required age
                if self.server.get_age_in_days() < min_server_age:
                    # Create an embed for server age requirement failure
                    embed = discord.Embed(
                        title="ISAC v2 Server Validation",
                        description="Enforces whitelist status and minimum server age",
                        color=discord.Color.red(),
                    )
                    embed.add_field(
                        name="Error",
                        value="Server age requirements not met. Unable to proceed.",
                        inline=False,
                    )
                    embed.set_footer(
                        text=f"This server must be at least {min_server_age} days old."
                    )

                    return {"status": False, "error": embed}

        # If all checks pass, return a success status
        return {"status": True}
