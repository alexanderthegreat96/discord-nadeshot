from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
import discord
from services.IsacApi import IsacApiWrapper
from utils.format_number import FormatNumber
from models.DiscordLog import DiscordLog
from utils.user_info import UserInfo
from factory.LogFactory import LogFactory
from services.QueueMessageProcessor import QueueMessageProcessor
from core.Logger import Logger
from utils.helpers import remove_urls, is_dm, humanize
from services.TrackHistory import TrackHistory
import pendulum
from typing import Optional


class Track:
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

        self.format_number: FormatNumber = FormatNumber()
        self.isac_api = IsacApiWrapper()
        self.logger: Logger = Logger("Isac-Track").get_logger()

        self.user_info: UserInfo = UserInfo(self.discord_user.user_id)
        self.processor: QueueMessageProcessor = QueueMessageProcessor(self.logger)

    def should_global_track(self):
        if is_dm(self.ctx) and self.user_info.is_staff():
            return True

        return False

    def send_notification_if_cheater(
        self, is_cheater: False, is_boosted: False, identifier: str
    ) -> None:
        if not is_cheater:
            return

        if is_cheater and not is_boosted:
            self.processor.send_to_queue(
                queue_name_env_key="REDIS_LATEST_CHEATER_QUEUE",
                item=identifier,
                is_unique=True,
                item_id=identifier,
            )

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

    def log_track_history(
        self,
        platform: str,
        username: str,
        identifier: str,
        is_cheater: bool,
        is_boosted: bool,
        is_cheater_companion: bool,
        accounts: list,
    ):
        track_history: TrackHistory = TrackHistory(self.discord_user.user_id, platform)
        track_history.add_item(
            {
                "username": username,
                "identifier": identifier,
                "is_cheater": is_cheater,
                "is_boosted": is_boosted,
                "is_cheater_companion": is_cheater_companion,
                "accounts": accounts,
                "tracked_at": pendulum.now().to_datetime_string(),
            }
        )

    async def main(self):
        if not self.input_arguments:
            await self.response.send(
                "```Something went wrong. Unable to parse arguments provided to the command.```"
            )
            return

        if "help" in self.args:
            helpEmbed = discord.Embed(
                title="ISAC v2 Helper",
                description="Showcases how to use the track command.",
                color=discord.Color.blue(),
            )
            helpEmbed.add_field(
                name="/dth track",
                value="```Uses the core API for pulling player data ```"
                      "```Usage:\n"
                      "/dth track <username> (defaults to uplay)  \n"
                      "/dth track psn <username>   \n"
                      "/dth track xbox <username> / [username with spaces] \n"
                      "Example:\n"
                      " - /dth track hackologist\n"
                      " - /dth track xbox plumconch836\n"
                      " - /dth track xbox [im a player]\n"
                      " - /dth track psn panicpani\n"
                      "IMPORTANT:\n"
                      " - DO NOT USE [] unless the username contains spaces. This happens normally on xbox.\n"
                      " - You may use the flag: --use-ai, at the end of your query. (Show AI Anti-Cheat Response)\n"
                      " - ex: /dth track somedude123 --use-ai"
                      "```",
                inline=False,
            )

            await self.response.send(helpEmbed)
            return

        if "track" in self.args:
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
                username = self.input_arguments["track"]

            if username and platform and friendly_platform:
                # handle spaces
                # by default the framework
                # will replace argument spaces with _
                # we also have to check if the raw argument contains []

                arg_input = list(self.args)

                encapsulated = False
                if len(arg_input):
                    for arg in arg_input:
                        if "[" in arg:
                            encapsulated = True

                if encapsulated:
                    username = username.replace("_", " ")

                track_desc: str = (
                    "Tracks usernames based on user input. Always ensure the username is correct for accurate results. "
                    "The system can also detect cheaters or their companions by referencing previously indexed usernames.\n"
                    "Use [/dth search <insert-username-here>] to perform a search."
                )

                if self.should_global_track():
                    track_desc: str = (
                        "Tracks usernames globally based on user input. Make sure the name is accurate for best results. "
                        "The system can identify users through their previously indexed names.\n"
                        "Run [/dth search <insert-username-here>] to look for matches."
                    )

                track = discord.Embed(
                    title="ISAC v2 Tracker",
                    description=f"```{track_desc}```",
                    color=embed_color,
                )

                track.add_field(
                    name="Discord Username",
                    value=self.discord_user.username,
                    inline=True,
                )
                track.add_field(
                    name="Platform", value=friendly_platform, inline=True
                )
                track.add_field(
                    name="Provided Username",
                    value="```" + username + "```",
                    inline=False,
                )

                track.set_footer(text="ISAC v2")

                await self.response.send(track)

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

                self.send_notification_if_cheater(
                    player["data"]["isCheater"],
                    player["data"]["isBoosted"],
                    player["data"]["identifier"],
                )

                self.log_track_history(
                    platform=platform,
                    username=player["data"]["username"],
                    identifier=player["data"]["identifier"],
                    is_cheater=player["data"]["isCheater"],
                    is_boosted=player["data"]["isBoosted"],
                    is_cheater_companion=player["data"]["isCheaterCompanion"],
                    accounts=player["data"]["accounts"],
                )

                log_factory: LogFactory = LogFactory(
                    log_type="track",
                    command="track",
                    platform=platform,
                    query_str=username,
                    identifier=player["data"]["identifier"],
                    server_id=self.discord_server.server_id,
                    server_name=self.discord_server.server_name,
                    user_id=self.discord_user.user_id,
                    user_name=self.discord_user.username,
                    is_cheater=player["data"]["isCheater"],
                    is_boosted=player["data"]["isBoosted"],
                    is_cheater_companion=player["data"]["isCheaterCompanion"],
                )
                log_factory.log_to_database()

                # log = Log(self.bot, self.ctx, username, 'track', friendly_platform)
                # await log.log()

                data = player["data"]

                # anticheat data
                anti_cheat_data: dict = self.isac_api.anti_cheat(
                    time_played=data["stats"]["timePlayed"],
                    weapon_hits=data["stats"]["sumHits"],
                    headshots=data["stats"]["headshots"],
                    bodyshots=data["stats"]["bodyshots"],
                    headshot_kills=data["stats"]["killsHeadshot"],
                    npc_kills=data["stats"]["killsNpc"],
                    critical_hits=data["stats"]["sumCriticalHits"],
                )

                cheater_probability: str = "0%"
                if anti_cheat_data["status"]:
                    anti_cheat_result = anti_cheat_data.get("data")
                    cheater_probability = (
                        anti_cheat_result.get("cheater_probability") or "0%"
                    )

                nicknameList = ""
                if data["nicknames"]:
                    nicknameList += "```" + ",".join(data["nicknames"]) + "```"
                else:
                    nicknameList += "```No data```"

                comments = ""
                if data["comments"]:
                    for comment in data["comments"]:
                        comments += comment["comment"] + "\n"
                else:
                    comments = "No data"

                merits = ""

                if data["customMerits"] is not None:
                    for custom in data["customMerits"]:
                        if custom:
                            merits += "- [!] " + custom + "\n"

                if data["merits"] is not None:
                    for item in data["merits"]:
                        if item:
                            merits += "- " + item + "\n"

                if merits == "":
                    merits = "No merits found."

                accounts = ""
                if data["accounts"]:
                    for account in data["accounts"]:
                        if isinstance(account, dict):
                            username_str = account.get("username") or str(account.get("id", "Unknown"))
                        else:
                            username_str = str(account)
                        accounts += f"- {username_str}\n"
                else:
                    accounts = "No data."

                legacy = ""
                if data["legacyNicknames"]:
                    for nickname in data["legacyNicknames"]:
                        legacy += "- " + nickname + "\n"
                else:
                    legacy = "No data."

                generalInfo = "```"

                generalInfo += "Username: " + data["username"] + "\n"
                generalInfo += (
                    "Total Playtime: " + data["stats"]["timePlayedFormatted"] + "\n"
                )
                generalInfo += (
                    "Time played DZ: "
                    + str(data["stats"]["timePlayedDarkZoneFormatted"])
                    + "\n"
                )
                generalInfo += (
                    "Time played rogue: "
                    + str(data["stats"]["timePlayedRogueFormatted"])
                    + "\n"
                )
                generalInfo += (
                    "Longest time rogue: "
                    + str(data["stats"]["timePlayedRogueLongestFormatted"])
                    + "\n"
                )
                generalInfo += (
                    "Time played PVE: "
                    + str(data["stats"]["timePlayedPveFormatted"])
                    + "\n"
                )
                generalInfo += (
                    "DZ Level: " + str(data["stats"]["darkzoneLevel"]) + "\n"
                )
                generalInfo += (
                    "Conflict Level: " + str(data["stats"]["conflictLevel"]) + "\n"
                )
                generalInfo += (
                    "Items Looted: "
                    + self.format_number.format(data["stats"]["itemsLooted"])
                    + "\n"
                )
                generalInfo += (
                    "Open World XP: "
                    + self.format_number.format(data["stats"]["openWorldXp"])
                    + "\n"
                )
                generalInfo += (
                    "Clan XP: "
                    + self.format_number.format(data["stats"]["clanXp"])
                    + "\n"
                )
                generalInfo += (
                    "PVP XP: "
                    + self.format_number.format(data["stats"]["pvpXp"])
                    + "\n"
                )
                generalInfo += (
                    "DZ XP: "
                    + self.format_number.format(data["stats"]["darkZoneXp"])
                    + "\n"
                )
                generalInfo += (
                    "Commendation Score: "
                    + str(data["stats"]["commendationScore"])
                    + "\n"
                )
                generalInfo += (
                    "Latest Gearscore: "
                    + str(data["stats"]["latestGearScore"])
                    + "\n"
                )
                generalInfo += (
                    "E-Credits: "
                    + self.format_number.format(data["stats"]["eCredits"])
                    + "\n"
                )
                generalInfo += (
                    "Crafted Exotics: "
                    + self.format_number.format(data["stats"]["craftedExotics"])
                    + "\n"
                )
                generalInfo += (
                    "Bounties Completed: "
                    + self.format_number.format(data["stats"]["bountiesCompleted"])
                    + "\n"
                )

                generalInfo += "```"

                analysis = "```"
                analysis += (
                    "Average Headshots /hour: "
                    + self.format_number.format(data["combat"]["headshotsPerHour"])
                    + "\n"
                )
                analysis += (
                    "Average Bodyshots /hour: "
                    + self.format_number.format(data["combat"]["bodyshotsPerHour"])
                    + "\n"
                )
                analysis += (
                    "Average Critical Hits /hour: "
                    + self.format_number.format(
                        data["combat"]["criticalHitsPerHour"]
                    )
                    + "\n"
                )
                analysis += (
                    "Average Weapon Hits /hour: "
                    + self.format_number.format(data["combat"]["hitsPerHour"])
                    + "\n"
                )

                analysis += (
                    "Weapon Hits: "
                    + self.format_number.format(data["combat"]["hits"])
                    + "\n"
                )
                analysis += (
                    "Bodyshots: "
                    + self.format_number.format(data["combat"]["bodyshots"])
                    + "\n"
                )
                analysis += (
                    "Headshots: "
                    + self.format_number.format(data["combat"]["headshots"])
                    + "\n"
                )
                analysis += (
                    "Headshot Percentage: "
                    + self.format_number.format(
                        data["combat"]["percentageOfHeadshots"]
                    )
                    + "%\n"
                )
                analysis += (
                    "Bodyshot Percentage: "
                    + self.format_number.format(
                        data["combat"]["percentageOfBodyshots"]
                    )
                    + "%\n"
                )
                analysis += (
                    "BS to HS Ratio: " + str(data["combat"]["bsToHsRatio"]) + "\n"
                )
                analysis += (
                    "HS to BS Ratio: " + str(data["combat"]["hsToBsRatio"]) + "\n"
                )

                analysis += "```"

                combatInfo = "```"

                combatInfo += (
                    "NPC Kills: "
                    + self.format_number.format(data["stats"]["killsNpc"])
                    + "\n"
                )
                combatInfo += (
                    "Rogue Kills: "
                    + self.format_number.format(data["stats"]["roguesKilled"])
                    + "\n"
                )
                combatInfo += (
                    "PVP Kills: "
                    + self.format_number.format(data["stats"]["killsPvp"])
                    + "\n"
                )
                combatInfo += (
                    "Headshot Kills: "
                    + self.format_number.format(data["stats"]["killsHeadshot"])
                    + "\n"
                )
                combatInfo += (
                    "Skill Kills: "
                    + self.format_number.format(data["stats"]["sumSkillKills"])
                    + "\n"
                )
                combatInfo += (
                    "Ensnare Kills: "
                    + self.format_number.format(data["stats"]["ensnareKills"])
                    + "\n"
                )
                combatInfo += (
                    "Burn Kills: "
                    + self.format_number.format(data["stats"]["burningKills"])
                    + "\n"
                )
                combatInfo += (
                    "Bleed Kills: "
                    + self.format_number.format(data["stats"]["bleedingKills"])
                    + "\n"
                )
                combatInfo += (
                    "Shock Kills: "
                    + self.format_number.format(data["stats"]["shockKills"])
                    + "\n"
                )
                combatInfo += (
                    "Grenade Kills: "
                    + self.format_number.format(data["stats"]["grenadeKills"])
                    + "\n"
                )
                combatInfo += (
                    "Demolitionist Kills: "
                    + self.format_number.format(data["stats"]["demolitionistKills"])
                    + "\n"
                )
                combatInfo += (
                    "Gunner Kills: "
                    + self.format_number.format(data["stats"]["gunnerKills"])
                    + "\n"
                )
                combatInfo += (
                    "Survivalist Kills: "
                    + self.format_number.format(data["stats"]["survivalistKills"])
                    + "\n"
                )
                combatInfo += (
                    "Sharpshooter Kills: "
                    + self.format_number.format(data["stats"]["sharpshooterKills"])
                    + "\n"
                )
                combatInfo += (
                    "Firewall Kills: "
                    + self.format_number.format(data["stats"]["firewallKills"])
                    + "\n"
                )
                combatInfo += (
                    "Technician Kills: "
                    + self.format_number.format(data["stats"]["technicianKills"])
                    + "\n"
                )
                combatInfo += (
                    "Black Tusks Killed: "
                    + self.format_number.format(data["stats"]["blackTuskKilled"])
                    + "\n"
                )
                combatInfo += (
                    "True Sons Killed: "
                    + self.format_number.format(data["stats"]["trueSonsKilled"])
                    + "\n"
                )
                combatInfo += (
                    "Outcasts Killed: "
                    + self.format_number.format(data["stats"]["outcastsKilled"])
                    + "\n"
                )
                combatInfo += (
                    "Hyenas Killed: "
                    + self.format_number.format(data["stats"]["hyenasKilled"])
                    + "\n"
                )

                combatInfo += "```"

                isCheater = ""

                if data["isCheater"]:
                    if data["isBoosted"]:
                        isCheater = "No cheater flag applied."
                    else:
                        isCheater = "!!! Confirmed Cheater !!!"

                else:
                    isCheater = "No cheater flag applied."

                isCheaterCompanion = ""

                if data["isCheaterCompanion"]:
                    isCheaterCompanion = "!! User is playing with cheaters !!"

                else:
                    isCheaterCompanion = "No cheater companion mark."

                isLegit = ""

                if data["legitimacy"] == "legit":
                    isLegit = "No anomalies detected."
                else:
                    if data["isBoosted"]:
                        isLegit = "Stats appear skewed up."
                    else:
                        isLegit = "Warning: Systems detected anomalies."

                embed = discord.Embed(colour=embed_color)
                embed.title = data["username"] + "'s avatar"
                embed.set_image(url=data["avatarUrl"])
                embed.set_footer(text="ISAC v2")

                await self.response.send(embed)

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
                    name="Days until username change",
                    value=data["usernameChangeWhen"],
                    inline=False,
                )
                general.add_field(
                    name="Profile Searches",
                    value=DiscordLog.countProfileSearches(
                        data["identifier"], platform
                    ),
                    inline=False,
                )

                if self.should_show_private(
                    data["isCheater"],
                    data["isBoosted"],
                    data["isCheaterCompanion"],
                ):
                    general.add_field(
                        name="Nicknames", value=nicknameList, inline=False
                    )
                else:
                    general.add_field(
                        name="Nicknames",
                        value="```Unavailable.```",
                        inline=False,
                    )

                general.add_field(
                    name="Comments",
                    value="```" + remove_urls(comments) + "```",
                    inline=True,
                )

                general.add_field(
                    name="Listed Merits",
                    value="```" + merits + "```",
                    inline=False,
                )

                if data["isBoosted"]:
                    general.add_field(
                        name="Notice",
                        value="```This is a boosted account.```",
                        inline=False,
                    )

                if data["isCheater"] and not data["isBoosted"]:
                    general.add_field(
                        name="Cheater Probability",
                        value="```" + cheater_probability + "```",
                    )

                general.add_field(
                    name="Suspicious Activity",
                    value="```" + isLegit + "```",
                    inline=False,
                )

                general.add_field(
                    name="Cheater Record",
                    value="```" + isCheater + "```",
                    inline=False,
                )

                general.add_field(
                    name="Cheater Companion Record",
                    value="```" + isCheaterCompanion + "```",
                    inline=False,
                )

                general.add_field(
                    name="Account Information", value=generalInfo, inline=False
                )
                general.add_field(
                    name="Combat Information", value=combatInfo, inline=False
                )
                general.add_field(
                    name="Combat Analysis", value=analysis, inline=False
                )
                await self.response.send(general)

                accounts_embed = discord.Embed(
                    title="Accounts",
                    description="Will list all indexed accounts up to date. This list has local account\nindex equivalents.",
                    colour=embed_color,
                )
                if self.should_show_private(
                    data["isCheater"],
                    data["isBoosted"],
                    data["isCheaterCompanion"],
                ):
                    accounts_embed.add_field(
                        name="Username List",
                        value=f"```{accounts}```",
                        inline=False,
                    )
                else:
                    accounts_embed.add_field(
                        name="Username List",
                        value="```Not available for legit players.```",
                    )

                accounts_embed.set_footer(text="ISAC v2")
                await self.response.send(accounts_embed)

                legacy_accounts_embed = discord.Embed(
                    title="Legacy / Pre-ISAC Accounts",
                    description="Will list accounts pulled from external sources. Simply a username\nhistory, without local equivalents.",
                    colour=embed_color,
                )

                if self.should_show_private(
                    data["isCheater"],
                    data["isBoosted"],
                    data["isCheaterCompanion"],
                ):
                    legacy_accounts_embed.add_field(
                        name="Username List",
                        value=f"```{legacy}```",
                        inline=False,
                    )
                else:
                    legacy_accounts_embed.add_field(
                        name="Username List",
                        value="```Not available for legit players.```",
                        inline=False,
                    )

                legacy_accounts_embed.set_footer(text="ISAC v2")
                await self.response.send(legacy_accounts_embed)

                if data["links"]:
                    embed = discord.Embed(
                        title="Found links",
                        description="Auto-appends links from comments",
                        colour=embed_color,
                    )
                    i = 0
                    for link in data["links"]:
                        i = i + 1
                        embed.add_field(
                            name="Link " + str(i), value=link, inline=False
                        )
                        embed.set_footer(text="ISAC v2")
                    await self.response.send(embed)

                if "--use-ai" in self.input_arguments:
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

                    ai_result: dict = anti_cheat_data

                    if ai_result["status"]:
                        # Make sure the call succeeded and we got data back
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

            return