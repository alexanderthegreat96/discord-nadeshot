from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from models.DiscordProfile import DiscordProfile
import discord
from utils.helpers import is_dm
from typing import Optional


class Profiles:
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

    async def main(self) -> None:
        profiles = DiscordProfile.where(
            "discord_user_id", "=", self.discord_user.user_id
        ).get()

        if not profiles:
            await self.response.send(
                "```Unable to retrieve any profiles. You haven't registered any. To register, run: [/dth register help]```"
            )
            return

        await self.response.send(
            "```In order to see your registered username / nickname, run this command in DMs.```"
        )

        for profile in profiles:
            username = profile.registered_username
            nickname = profile.nickname
            platform = profile.platform

            match platform:
                case "uplay":
                    embed_color = discord.Color.blue()
                    friendly_platform = "PC / Ubisoft Connect"
                    platform = "uplay"
                case "xbl":
                    embed_color = discord.Color.dark_green()
                    friendly_platform = "XBOX LIVE"
                    platform = "xbl"
                case "psn":
                    embed_color = discord.Color.dark_blue()
                    friendly_platform = "Playstation Network"
                    platform = "psn"
                case _:
                    embed_color = discord.Color.blue()
                    friendly_platform = "Any Platform"
                    platform = "any"

            profile = discord.Embed(
                title="ISAC Profile",
                description="Profile registered.",
                color=embed_color,
            )
            if is_dm(self.ctx):
                profile.add_field(
                    name="Registered Username", value=username, inline=False
                )
                profile.add_field(name="Nickname", value=nickname, inline=False)

            profile.add_field(name="Platform", value=friendly_platform, inline=False)
            profile.set_footer(text="ISAC v2")

            await self.response.send(profile)
