from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext.commands import Context
from utils.user_info import UserInfo
import discord


class BeforeRequiresUserProfile:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx
        self.command_data: dict = command_data

        self.user_info: UserInfo = UserInfo(self.user.get_user_id())

    def main(self) -> dict:
        """
        Checks if the user has an active profile.
        Returns a dictionary with status and, if applicable, an error message and Discord embed.
        """
        if not self.user_info.is_staff() and not self.user_info.has_profile():
            # Create an embed for missing user profile
            embed = discord.Embed(
                title="ISAC v2 Profile System",
                description="Enforces an active profile",
                color=discord.Color.red(),
            )
            embed.add_field(
                name="Error",
                value="A profile is required to use this command. Please run [/dth register help].",
                inline=False,
            )
            embed.set_footer(
                text="Please create a profile in order to use this command."
            )

            return {"status": False, "error": embed}

        return {"status": True}
