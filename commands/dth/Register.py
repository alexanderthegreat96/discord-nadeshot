from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
import discord
from models.DiscordProfile import DiscordProfile
from services.IsacApi import IsacApiWrapper
from factory.LogFactory import LogFactory
from typing import Optional


class Register:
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
            registerEmbed = discord.Embed(
                title="ISAC v2 Profile System",
                description="How to use the functionality (Only 1 account per 1 user per 1 platform is allowed. Meaning you can have a maximum of 3 profiles.)",
                color=discord.Color.blue(),
            )

            registerEmbed.add_field(
                name="Usage",
                value="```/dth register -u <your-username> -p <platform> -n <nickname>```",
                inline=False,
            )

            registerEmbed.add_field(
                name="Parameters",
                value="Check below for the full explanation of each parameter",
                inline=False,
            )

            registerEmbed.add_field(
                name="-u <username>",
                value="```Provide your current in game username.\n"
                "IMPORTANT: If your username contains spaces, "
                "put it in between square brackets [].\n"
                "eg: username 123 becomes [username 123]```",
                inline=False,
            )

            registerEmbed.add_field(
                name="-p <platform>",
                value="Can take only 3 values: pc, psn and xbox.",
                inline=False,
            )

            registerEmbed.add_field(
                name="-n <nickname>",
                value="Provide your original / legacy nickname that everybody knows you by.",
                inline=False,
            )

            registerEmbed.add_field(
                name="Example",
                value="```/dth register -u mikeforever123 -p pc -n mikeforever123```",
                inline=False,
            )
            registerEmbed.add_field(
                name="Example for XBOX (Where people have spaces in their names)",
                value="```/dth register -u [username 123] -p xbox -n [nickname 123]```",
                inline=False,
            )

            await self.response.send(registerEmbed)
            return

        if (
            "-u" in self.input_arguments
            and self.input_arguments["-u"]
            and "-p" in self.input_arguments
            and self.input_arguments["-p"]
            and "-n" in self.input_arguments
            and self.input_arguments["-n"]
        ):
            username = self.input_arguments["-u"]
            platform = self.input_arguments["-p"]
            nickname = self.input_arguments["-n"]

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

                self.isac_api.set_platform(platform)
                find_player = self.isac_api.track_by_username(username)

                if "error" not in find_player:
                    platform_username = find_player["data"]["username"]
                    platform_identifier = find_player["data"]["identifier"]
                    playtime = find_player["data"]["stats"]["timePlayed"]
                    
                    # Check if the Discord user already has an account for this platform
                    existing_by_discord = (
                        DiscordProfile.where("platform", "=", platform)
                        .where("discord_user_id", "=", self.discord_user.user_id)
                        .count()
                    )

                    # Check if the in-game account is already registered with any Discord user
                    existing_by_identifier = (
                        DiscordProfile.where("platform", "=", platform)
                        .where("identifier", "=", platform_identifier)
                        .count()
                    )
                    
                    # check if the account playtime is lower than 150h
                    
                    invalid_playtime: bool = playtime < 150

                    if existing_by_discord >= 1:
                        await self.ctx.channel.send(
                            "```Profile creation failed: Your Discord account already has a registered account for "
                            + friendly_platform
                            + ".```"
                        )
                        return
                    
                    elif existing_by_identifier >= 1:
                        await self.ctx.channel.send(
                            "```Profile creation failed: This in-game account is already registered with another Discord user.```"
                        )
                        return
                    
                    elif invalid_playtime:
                        await self.response.send("```Profile creation failed: the account does not meet the minimum playtime requirement of 150h.```")
                        return

                    else:
                        log_factory: LogFactory = LogFactory(
                            log_type="register",
                            command="register",
                            platform=platform,
                            query_str=username,
                            identifier=find_player["data"]["identifier"],
                            server_id=self.discord_server.server_id,
                            server_name=self.discord_server.server_name,
                            user_id=self.discord_user.user_id,
                            user_name=self.discord_user.username,
                            is_cheater=find_player["data"]["isCheater"],
                            is_boosted=find_player["data"]["isBoosted"],
                            is_cheater_companion=find_player["data"][
                                "isCheaterCompanion"
                            ],
                        )

                        log_factory.log_to_database()

                        try:
                            DiscordProfile.create(
                                discord_user_id=self.discord_user.user_id,
                                discord_user_name=self.discord_user.username,
                                registered_username=platform_username,
                                identifier=platform_identifier,
                                nickname=nickname,
                                platform=platform,
                                is_boosted=find_player["data"]["isBoosted"],
                                is_cheater_companion=find_player["data"][
                                    "isCheaterCompanion"
                                ],
                                is_cheater=find_player["data"]["isCheater"],
                            )

                            registerEmbed = discord.Embed(
                                title="ISAC v2 Profile System",
                                description="Account created successfully",
                                color=embed_color,
                            )

                            registerEmbed.add_field(
                                name="Message",
                                value="Your "
                                + friendly_platform
                                + " account has been bound to this discord account.",
                                inline=False,
                            )

                            registerEmbed.add_field(
                                name="Discord Username",
                                value=self.discord_user.username,
                                inline=False,
                            )

                            registerEmbed.add_field(
                                name="Registered Username",
                                value=platform_username,
                                inline=False,
                            )

                            registerEmbed.add_field(
                                name="Platform", value=friendly_platform, inline=False
                            )

                            registerEmbed.add_field(
                                name="Provided Nickname", value=nickname, inline=False
                            )

                            await self.ctx.channel.send(embed=registerEmbed)
                        except Exception as e:
                            await self.ctx.channel.send(
                                "```Database error: " + str(e) + "```"
                            )
                else:
                    await self.ctx.channel.send(
                        "```Cannot create profile: No data found for this username and platform combo.```"
                    )
            else:
                await self.ctx.channel.send(
                    "```Error: [-p] platform ONLY ACCEPTS: [pc, psn, xbox] as inputs\n"
                    "Example: /dth register -u alexanderdth -p pc -n alexanderdth```"
                )
        else:
            await self.ctx.channel.send(
                "```Missing required parameters\n"
                "Username (-u) MUST be provided\n"
                "Platform (-p) [pc, psn, xbox] MUST be provided\n"
                "Nickname (-n) MUST be provided\n"
                "Please run: /dth register help```"
            )
