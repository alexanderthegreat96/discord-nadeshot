from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from discord.ext.commands import Context
from core.Config import Config
from utils.user_info import UserInfo
from utils.server_info import ServerInfo
from utils.helpers import get_time_remaining
import discord


class BeforeBanCheck:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx

        self.config: Config = Config()

    def main(self):
        user_info = UserInfo(self.user.get_user_id())
        user_data = user_info.get_user_data()

        # staff members can use the system if the server is banned
        if user_info.is_staff():
            return {"status": True}

        if self.server.get_guild_id() != 0:
            server_info = ServerInfo(self.server.get_guild_id())
            server_data = server_info.server_data()

            reason = "N/A"
            expires_at = "N/A"
            is_permanent = False
            author = 0

            if server_data is not None and server_data.banned_server:
                banned_data = server_data.banned_server

                reason = banned_data.reason or reason
                expires_at = (
                    get_time_remaining(str(banned_data.expires_at)) or expires_at
                )
                is_permanent = banned_data.is_permanent
                author = banned_data.author_id or author

                if server_info.is_banned_server():
                    embed = discord.Embed(
                        title="Access Denied: Server Banned",
                        description="This server is banned; all ISAC Systems are currently unavailable here.",
                        color=discord.Color.red(),
                    )

                    if author == 0:
                        embed.add_field(name="Ban Type", value="Automatic Ban")
                    else:
                        embed.add_field(name="Ban Type", value="Manual Ban")

                    embed.add_field(name="Reason", value=reason, inline=False)
                    if is_permanent != 1:
                        embed.add_field(
                            name="Expires in", value=expires_at, inline=False
                        )
                    else:
                        embed.add_field(
                            name="Permanent Ban",
                            value="Yes" if is_permanent else "No",
                            inline=False,
                        )
                    embed.set_footer(
                        text="Please contact support for more information."
                    )

                    return {
                        "status": False,
                        "error": embed,
                    }

        # Initialize variables to hold ban details
        reason = "N/A"
        expires_at = "N/A"
        is_permanent = False
        author = 0

        # Check if user data exists and user is banned
        if user_data is not None and user_data.is_banned:
            banned_data = user_data.is_banned
            reason = banned_data.reason or reason
            expires_at = get_time_remaining(str(banned_data.expires_at)) or expires_at
            is_permanent = banned_data.is_permanent
            author = banned_data.author_id or author

        # If the user is banned, create an embed message with ban details
        if user_info.is_banned_user():
            embed = discord.Embed(
                title="Access Denied: User Banned",
                description="You are banned; all ISAC Systems are currently unavailable to you.",
                color=discord.Color.red(),
            )

            if author == 0:
                embed.add_field(name="Ban Type", value="Automatic Ban")
            else:
                embed.add_field(name="Ban Type", value="Manual Ban")

            embed.add_field(name="Reason", value=reason, inline=False)
            if is_permanent != 1:
                embed.add_field(name="Expires in", value=expires_at, inline=False)
            else:
                embed.add_field(
                    name="Permanent Ban",
                    value="Yes" if is_permanent else "No",
                    inline=False,
                )
            embed.set_footer(text="Please contact support for more information.")

            return {
                "status": False,
                "error": embed,
            }

        return {"status": True}
