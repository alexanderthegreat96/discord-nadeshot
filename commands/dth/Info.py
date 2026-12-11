from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from utils.user_info import UserInfo
from utils.server_info import ServerInfo
from utils.helpers import get_time_remaining
import discord
from typing import Optional


class Info:
    def __init__(
        self,
        bot: commands.Bot,
        ctx: commands.Context,
        args: Optional[tuple] = None,
        authorization: Optional[list] = None,
        input_arguments: Optional[dict] = None,
    ) -> None:
        self.bot: commands.Bot = bot
        self.ctx: commands.Context = ctx
        self.authorization: list = authorization
        self.args: tuple = args
        self.input_arguments: dict = input_arguments

        self.response: SyncedResponse = SyncedResponse(ctx)
        self.discord_server: DiscordServer = DiscordServer(ctx)
        self.discord_user: DiscordUser = DiscordUser(ctx)

        self.user_info: UserInfo = UserInfo(self.discord_user.user_id)
        self.server_info: ServerInfo = ServerInfo(self.discord_server.server_id)

    async def main(self) -> None:
        # User Data
        user_data = self.user_info.get_user_data()
        user_age: int = self.user_info.get_user_age()
        user_is_whitelisted: str = "yes" if self.user_info.is_whitelisted() else "no"
        user_is_staff: bool = self.user_info.is_staff()
        user_creation_date: str = (
            user_data.signup_date if user_data.signup_date else "Not available"
        )
        global_name: str = (
            user_data.global_name if user_data.global_name else "Not available"
        )
        discord_user_name: str = (
            user_data.discord_user_name
            if user_data.discord_user_name
            else "Not available"
        )

        user_subscription_expiration_date: str = (
            get_time_remaining(str(user_data.user_subscription.expires_at))
            if user_data.user_subscription
            else "n/a"
        )
        user_subscription_plan: str = (
            user_data.user_subscription.plan_type
            if user_data.user_subscription
            else "trial"
        )
        user_subscription_is_permanent: str = (
            "yes"
            if user_data.user_subscription
            and user_data.user_subscription.is_permanent == 1
            else "no"
        )

        user_fields: list = []

        user_fields.append(("Username", f"```{self.discord_user.username}```"))
        user_fields.append(("User Age", f"```{user_age}```"))
        user_fields.append(("Account Creation Date", f"```{user_creation_date}```"))
        user_fields.append(("Global Name", f"```{global_name}```"))

        if user_is_staff:
            user_fields.append(
                (
                    "Staff Member",
                    "```This user is a staff member and does not have subscription data.```",
                )
            )
        else:
            user_fields.append(("Whitelisted", f"```{user_is_whitelisted}```"))

            if user_subscription_is_permanent == "no":
                user_fields.append(
                    (
                        "User Subscription Expiry",
                        f"```{user_subscription_expiration_date}```",
                    )
                )
            else:
                user_fields.append(
                    ("User Subscription Plan", f"```{user_subscription_plan}```")
                )
                user_fields.append(
                    (
                        "User Subscription is Permanent",
                        f"```{user_subscription_is_permanent}```",
                    )
                )

        user_embed: discord.Embed = self.make_info_embed(
            f"{self.discord_user.username}'s User Info",
            "Will return user information",
            user_fields,
            discord.Color.blue(),
        )
        await self.response.send(user_embed)

        if self.discord_server.server_id != 0:
            # Server Data
            server_data = self.server_info.server_data()
            server_age: int = server_data.age_in_days
            server_is_whitelisted: str = (
                "yes" if self.server_info.is_whitelisted_server() else "no"
            )

            server_subscription_expiration_date: str = (
                get_time_remaining(str(server_data.subscription.expires_at))
                if server_data.subscription
                else "No active subscription found"
            )
            server_subscription_plan: str = (
                server_data.subscription.plan_type
                if server_data.subscription
                else "trial"
            )
            server_subscription_is_permanent: str = (
                "yes"
                if server_data.subscription
                and server_data.subscription.is_permanent == 1
                else "no"
            )

            server_owner: str = (
                server_data.server_owner.discord_user_name
                if server_data.server_owner
                else "Not found"
            )

            server_fields: list = []

            # Always displayed fields
            server_fields.append(
                ("Server Name", f"```{server_data.discord_server_name}```")
            )
            server_fields.append(("Server Age", f"```{server_age} days old```"))
            server_fields.append(("Whitelisted", f"```{server_is_whitelisted}```"))
            server_fields.append(
                ("Permanent Subscription", f"```{server_subscription_is_permanent}```")
            )
            server_fields.append(("Server Owner", f"```{server_owner}```"))

            # Conditional field for Subscription Expiry based on Permanent Subscription
            if server_subscription_is_permanent == "no":
                server_fields.append(
                    (
                        "Subscription Expiry",
                        f"```{server_subscription_expiration_date}```",
                    )
                )
                server_fields.append(
                    ("Subscription Plan", f"```{server_subscription_plan}```")
                )

            server_embed: discord.Embed = self.make_info_embed(
                f"{self.discord_server.server_name}'s Server Info",
                "Displays various server information",
                server_fields,
                discord.Color.green(),
            )
            await self.response.send(server_embed)

    def make_info_embed(
        self, embed_title: str, embed_desc: str, fields: tuple, color: discord.Color
    ) -> discord.Embed:
        embed = discord.Embed(
            title=embed_title,
            description=embed_desc,
            color=color,
        )

        if fields:
            for name, value in fields:
                embed.add_field(name=name, value=value, inline=False)

        return embed
