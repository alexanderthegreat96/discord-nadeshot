from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext.commands import Context
from core.Config import Config
from models.BotSettings import BotSettings
from models.DiscordUser import DiscordUser
from utils.user_info import UserInfo
import discord
from core.Logger import Logger


class BeforeUserAge:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx
        self.logger: Logger = Logger(name="Middlewares: [before_user_age]").get_logger()
        self.config: Config = Config()

    def main(self):
        """
        Checks if the user meets staff, whitelist, and minimum age requirements.
        Returns a dictionary with status and, if applicable, an error message and Discord embed.
        """
        # Fetch the Discord user information from the database
        user_info = UserInfo(self.user.get_user_id())

        # Determine if the user is staff or whitelisted
        staff_record = user_info.is_staff()
        is_whitelisted = user_info.is_whitelisted()

        # Bypass check if user is staff or whitelisted
        if user_info.is_staff() or user_info.is_whitelisted():
            return {"status": True}

        # If the user is not staff or not whitelisted, check age restrictions
        min_user_age: int = BotSettings.get_minimum_user_age()

        # Check if the user's age is less than the minimum required age
        if self.user.get_age_in_days() < min_user_age:
            # Create an embed for user age requirement failure
            embed = discord.Embed(
                title="ISAC v2 User Validation",
                description="Enforces a certain user account age.",
                color=discord.Color.red(),
            )
            embed.add_field(
                name="Error",
                value=(
                    "Fresh account detected! Nice try, maybe if you wait 10k years you might get in. xD"
                ),
                inline=False,
            )
            embed.set_footer(text=f"User must be at least {min_user_age} days old.")

            return {"status": False, "error": embed}

        # If all checks pass, return a success status
        return {"status": True}
