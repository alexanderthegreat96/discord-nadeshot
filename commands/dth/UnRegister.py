from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.IsacApi import IsacApiWrapper
import discord
from models.DiscordProfile import DiscordProfile
from factory.LogFactory import LogFactory
from typing import Optional


class UnRegister:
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

        self.isac_api: IsacApiWrapper = IsacApiWrapper()

    async def main(self) -> None:
        if "help" in self.input_arguments:
            unRegisterEmbed = discord.Embed(
                title="ISAC v2 Profile System - Profile Removal",
                description="Using this endpoint will enable you to wipe a specific profile on a given platform.",
                color=discord.Color.blue(),
            )

            unRegisterEmbed.add_field(
                name="Usage",
                value="```/dth un-register -p <platform>```",
                inline=False,
            )

            unRegisterEmbed.add_field(
                name="Parameters",
                value="Check below for the full explanation of each parameter",
                inline=False,
            )

            unRegisterEmbed.add_field(
                name="-p <platform>",
                value="```Can take only 3 values: pc, psn and xbox.```",
                inline=False,
            )

            unRegisterEmbed.add_field(
                name="Example",
                value="```/dth un-register -p pc```",
                inline=False,
            )

            await self.response.send(unRegisterEmbed)
            return

        if "-p" in self.input_arguments and self.input_arguments["-p"]:
            platform = self.input_arguments["-p"]

            arg_input = list(self.args)

            encapsulated = False
            if len(arg_input):
                for arg in arg_input:
                    if "[" in arg:
                        encapsulated = True

            if encapsulated:
                username = username.replace("_", " ")
                nickname = nickname.replace("_", " ")

            if platform in ["pc", "psn", "xbox"]:
                friendly_platform = None
                embed_color = None

                if platform == "pc":
                    embed_color = discord.Color.blue()
                    friendly_platform = "PC / Ubisoft Connect"
                    platform = "uplay"

                elif platform == "xbox":
                    embed_color = discord.Color.dark_green()
                    friendly_platform = "XBOX LIVE"
                    platform = "xbl"

                elif platform == "psn":
                    embed_color = discord.Color.dark_blue()
                    friendly_platform = "Playstation Network"
                    platform = "psn"
                else:
                    embed_color = discord.Color.blue()
                    friendly_platform = "PC / Ubisoft Connect"
                    platform = "uplay"

                # find_player = self.isac_api.track_by_username(username)

                profile = (
                    DiscordProfile.where(
                        "discord_user_id", "=", self.discord_user.user_id
                    )
                    .where("platform", "=", platform)
                    .first()
                )

                if not profile:
                    await self.response.send(
                        f"```You have no profile registered on: {friendly_platform}. Aborting.```"
                    )
                    return

                await self.response.send(
                    f"```Profile found on: {friendly_platform}, will wipe, please wait...```"
                )

                log_factory: LogFactory = LogFactory(
                    log_type="unregister",
                    command="unregister",
                    platform=platform,
                    query_str="None",
                    identifier=profile.identifier,
                    server_id=self.discord_server.server_id,
                    server_name=self.discord_server.server_name,
                    user_id=self.discord_user.user_id,
                    user_name=self.discord_user.username,
                    is_cheater=0,
                    is_boosted=0,
                    is_cheater_companion=0,
                )
                log_factory.log_to_database()
                profile.delete()

                await self.response.send(f"```Profile removed.```")

        else:
            await self.response.send(
                "```Arguments: -p <platform> are mandatory and have not been provided.```"
            )
