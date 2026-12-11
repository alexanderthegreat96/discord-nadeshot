from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext.commands import Context
from utils.user_info import UserInfo
from utils.server_info import ServerInfo
import discord


class BeforeRequiresActiveSubscription:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx
        self.command_data: dict = command_data

        self.user_info: UserInfo = UserInfo(self.user.get_user_id())
        self.server_info: ServerInfo = ServerInfo(self.server.get_guild_id())

    def main(self) -> dict:
        """
        Checks if the server or user has an active subscription.
        Returns a dictionary with status and, if applicable, an error message and Discord embed.
        """
        # Check if the context is within a server (guild) by verifying guild ID
        if self.server.get_guild_id() != 0:
            # Allow staff members to bypass subscription checks
            if not self.user_info.is_staff():
                # Check if the server has an active subscription
                if not self.server_info.has_active_subscription():
                    # Create an embed for missing server subscription
                    embed = discord.Embed(
                        title="ISAC v2 Subscription System",
                        description="Enforces an active subscription",
                        color=discord.Color.red(),
                    )
                    embed.add_field(
                        name="Error",
                        value="An active subscription is required to use ISAC Systems on this server.",
                        inline=False,
                    )
                    embed.set_footer(text="Contact the staff for more information.")

                    return {"status": False, "error": embed}
        else:
            # Context is a Direct Message (DM)
            # Allow staff members to bypass subscription checks
            if (
                not self.user_info.is_staff()
                and not self.user_info.has_active_subscription()
            ):
                # Create an embed for missing user subscription in DMs
                embed = discord.Embed(
                    title="ISAC v2 Subscription System",
                    description="Enforces an active subscription",
                    color=discord.Color.red(),
                )
                embed.add_field(
                    name="Error",
                    value="An active subscription is required to access DM commands.",
                    inline=False,
                )
                embed.set_footer(text="Contact the staff.")

                return {"status": False, "error": embed}

        # If all checks pass, return success status without an embed
        return {"status": True}
