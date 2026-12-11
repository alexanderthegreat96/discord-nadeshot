from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
import discord
from services.IsacApi import IsacApiWrapper
from utils.helpers import is_dm, humanize
from utils.user_info import UserInfo
from typing import Optional


class AntiCheat:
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
        self.user_info: UserInfo = UserInfo(self.discord_user.user_id)

    def should_global_track(self):
        if is_dm(self.ctx) and self.user_info.is_staff():
            return True

        return False

    def should_show_private(
        self,
        is_cheater: bool = False,
        is_boosted=False,
        is_cheater_companion: bool = False,
    ):
        if is_dm(self.ctx) and self.user_info.is_staff():
            return True

        if is_cheater and not is_boosted:
            return True

        if is_cheater_companion:
            return True

        return False

    async def main(self):
        if self.input_arguments:
            if "help" not in self.args:
                platform = None
                username = None
                friendly_platform = None
                embed_color = None

                if "pc" in self.input_arguments:
                    embed_color = discord.Color.blue()
                    friendly_platform = "PC / Ubisoft Connect"
                    platform = "uplay"
                    username = self.input_arguments["pc"]

                elif "xbox" in self.input_arguments:
                    embed_color = discord.Color.dark_green()
                    friendly_platform = "XBOX LIVE"
                    platform = "xbl"
                    username = self.input_arguments["xbox"]

                elif "psn" in self.input_arguments:
                    embed_color = discord.Color.dark_blue()
                    friendly_platform = "Playstation Network"
                    platform = "psn"
                    username = self.input_arguments["psn"]
                else:
                    embed_color = discord.Color.blue()
                    friendly_platform = "PC / Ubisoft Connect"
                    platform = "uplay"
                    username = self.input_arguments["anti-cheat"]

                if username and platform and friendly_platform:
                    arg_input = list(self.args)

                    encapsulated = False
                    if len(arg_input):
                        for arg in arg_input:
                            if "[" in arg:
                                encapsulated = True

                    if encapsulated:
                        username = username.replace("_", " ")

                    anti_cheat = discord.Embed(
                        title="ISAC v2 AntiCheat",
                        description=f"```Uses our proprietary machine learning model to compute player legitimacy.```",
                        color=embed_color,
                    )

                    anti_cheat.add_field(
                        name="Discord Username",
                        value=self.discord_user.username,
                        inline=True,
                    )
                    anti_cheat.add_field(
                        name="Platform", value=friendly_platform, inline=True
                    )
                    anti_cheat.add_field(
                        name="Provided Username",
                        value="```" + username + "```",
                        inline=False,
                    )

                    anti_cheat.set_footer(text="ISAC v2")
                    await self.response.send(anti_cheat)

                    self.isac_api.set_platform(platform)

                    if self.should_show_private():
                        player = self.isac_api.track_by_username(username)
                    else:
                        player = self.isac_api.track_by_username(
                            username=username, reverse_search=False
                        )

                    if "error" in player or "data" not in player:
                        await self.response.send(
                            "```Unable to retrieve data for your query.```"
                        )
                        return

                    data = player["data"]

                    avatar_embed = discord.Embed(colour=embed_color)
                    avatar_embed.title = data["username"] + "'s avatar"
                    avatar_embed.set_image(url=data["avatarUrl"])
                    avatar_embed.set_footer(text="ISAC v2")

                    await self.response.send(avatar_embed)

                    general = discord.Embed(
                        title="Player information",
                        description="Showcases various player stats.",
                        color=embed_color,
                    )

                    general.set_footer(text="ISAC v2")

                    general.add_field(
                        name="Platform", value=friendly_platform, inline=False
                    )

                    general.add_field(
                        name="Username",
                        value=data["username"],
                        inline=False,
                    )

                    account_type: str = "Regular / Legit"
                    if data["isCheater"]:
                        if data["isBoosted"]:
                            account_type = "Boosted Account"
                        else:
                            account_type = "Confirmed Cheater"

                    general.add_field(
                        name="Account Type", value=account_type, inline=False
                    )

                    platform_display = ""
                    if platform in ["xbox", "xbl"]:
                        platform_display = "xbox"
                    elif platform == "psn":
                        platform_display = "psn"

                    if platform_display:
                        track_cmd = f"/dth track {platform_display} {username}"
                    else:
                        track_cmd = f"/dth track {username}"

                    track_help = (
                        f"```You may run `{track_cmd}` to check the full profile.```"
                    )

                    general.add_field(
                        name="Info",
                        value=track_help,
                        inline=False,
                    )

                    await self.response.send(general)

                    ai_result: dict = self.isac_api.anti_cheat(
                        time_played=data["stats"]["timePlayed"],
                        weapon_hits=data["stats"]["sumHits"],
                        headshots=data["stats"]["headshots"],
                        bodyshots=data["stats"]["bodyshots"],
                        headshot_kills=data["stats"]["killsHeadshot"],
                        npc_kills=data["stats"]["killsNpc"],
                        critical_hits=data["stats"]["sumCriticalHits"],
                    )

                    if data["isBoosted"]:
                        warning_embed = discord.Embed(
                            colour=discord.Color.orange(),
                            title="⚠️ Boosted Account Warning",
                            description=(
                                "You are running analysis on a **Boosted Account**. "
                                "Boosted accounts have cheater stats, therefore they will be "
                                "treated as confirmed cheaters by the analysis system."
                            ),
                        )
                        warning_embed.set_footer(text="ISAC v2")
                        await self.response.send(warning_embed)

                    if ai_result["status"]:
                        info = ai_result["data"]

                        # 1) Overview embed
                        overview = discord.Embed(
                            title="ISAC Neural Net", colour=embed_color
                        )
                        overview.add_field(
                            name="Is Cheater",
                            value=str(info.get("is_cheater")),
                            inline=False,
                        )
                        overview.add_field(
                            name="Cheater Probability",
                            value=info.get("cheater_probability"),
                            inline=False,
                        )

                        overview.add_field(
                            name="Classification Tier",
                            value=info.get("classification_tier"),
                            inline=False,
                        )

                        for metric, stats in info.get("computed", {}).items():
                            overview.add_field(
                                name=humanize(metric),
                                value=(
                                    "```\n"
                                    f"Input: {stats.get('input_value')}\n"
                                    f"Deviation: {stats.get('deviation_value')} ({stats.get('deviation_percentage')}%)\n"
                                    f"Z-Score: {stats.get('z_score')} (Std: {stats.get('std_z_score')})\n"
                                    f"Flag: {stats.get('flag')}\n"
                                    "```"
                                ),
                                inline=False,
                            )

                        overview.set_footer(text="ISAC Neural Net")
                        await self.response.send(overview)
                    else:
                        await self.response.send(
                            "```The AI was unable to compute. Either an API Issue or the player's stats do not meet the criteria.```"
                        )

                else:
                    await self.response.send(
                        "```Unable to query data. Missing: username | platform```"
                    )
            else:
                helpEmbed = discord.Embed(
                    title="ISAC v2 Helper",
                    description="Showcases how to use the Anti-Cheat command.",
                    color=discord.Color.blue(),
                )
                helpEmbed.add_field(
                    name="/dth anti-cheat",
                    value="```Uses the ISAC Neural Net to compute if someone is cheating.```"
                    "```Usage:\n"
                    "/dth anti-cheat <username> (defaults to uplay)  \n"
                    "/dth anti-cheat psn <username>   \n"
                    "/dth anti-cheat xbox <username> / [username with spaces] \n"
                    "Example:\n"
                    " - /dth anti-cheat hackologist\n"
                    " - /dth anti-cheat xbox plumconch836\n"
                    " - /dth anti-cheat xbox [im a player]\n"
                    " - /dth anti-cheat psn panicpani\n"
                    "IMPORTANT:\n"
                    " - DO NOT USE [] unless the username contains spaces. This happens normally on xbox."
                    "```",
                    inline=False,
                )

                await self.response.send(helpEmbed)

        else:
            await self.response.send(
                "```Something went wrong. Unable to parse arguments provided to the command.```"
            )
