from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from models.DiscordProfile import DiscordProfile
from utils.format_number import FormatNumber
from models.DiscordLog import DiscordLog
from core.Config import Config
from factory.LogFactory import LogFactory
from services.IsacApi import IsacApiWrapper
import discord
from utils.helpers import remove_urls, is_dm, humanize
from core.Cache import Cache
from typing import Optional


class Me:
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

        config: Config = Config()
        self.response: SyncedResponse = SyncedResponse(ctx)
        self.discord_server: DiscordServer = DiscordServer(ctx)
        self.discord_user: DiscordUser = DiscordUser(ctx)
        self.format_number: FormatNumber = FormatNumber()
        self.cache: Cache = Cache(
            config.env().get("ISAC_API_REDIS_KEY", "str", "isac-v2-api")
        )

        self.isac_api: IsacApiWrapper = IsacApiWrapper()

    async def main(self) -> None:
        platform = None
        friendly_platform = None
        embed_color = None

        platform = None
        friendly_platform = None
        embed_color = None

        if "pc" in self.input_arguments:
            embed_color = discord.Color.blue()
            friendly_platform = "PC / Ubisoft Connect"
            platform = "uplay"

        elif "xbox" in self.input_arguments:
            embed_color = discord.Color.dark_green()
            friendly_platform = "XBOX LIVE"
            platform = "xbl"

        elif "psn" in self.input_arguments:
            embed_color = discord.Color.dark_blue()
            friendly_platform = "Playstation Network"
            platform = "psn"
        else:
            embed_color = discord.Color.blue()
            friendly_platform = "Any Platform"
            platform = "any"

        if not platform and friendly_platform:
            await self.response.send("```Platform is mandatory```")
            return

        if platform == "any":
            profile = (
                DiscordProfile.where("discord_user_id", "=", self.discord_user.user_id)
                .order_by("created_at", "desc")
                .first()
            )

        else:
            profile = (
                DiscordProfile.where("discord_user_id", "=", self.discord_user.user_id)
                .where("platform", "=", platform)
                .first()
            )
        if not profile:
            await self.response.send(
                "```Error: You have no profile registered on: "
                + friendly_platform
                + ".\n"
                "You have to register one.\n"
                "Check [/dth register help]```"
            )
            return

        username = profile.registered_username
        identifier = profile.identifier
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
            title="ISAC Profile", description="Your personal profile", color=embed_color
        )
        if is_dm(self.ctx):
            profile.add_field(name="Registered Username", value=username, inline=False)
            profile.add_field(name="Nickname", value=nickname, inline=False)

        profile.add_field(name="Platform", value=friendly_platform, inline=False)
        profile.set_footer(text="ISAC v2")

        await self.response.send(profile)

        self.cache.reset_data(f"accounts:{identifier}")
        player = self.isac_api.set_platform(platform).track_by_identifier(identifier)

        if "error" not in player:
            log_factory: LogFactory = LogFactory(
                log_type="me",
                command="me",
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
                    accounts += "- " + account + "\n"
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
            generalInfo += "DZ Level: " + str(data["stats"]["darkzoneLevel"]) + "\n"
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
                "Clan XP: " + self.format_number.format(data["stats"]["clanXp"]) + "\n"
            )
            generalInfo += (
                "PVP XP: " + self.format_number.format(data["stats"]["pvpXp"]) + "\n"
            )
            generalInfo += (
                "DZ XP: "
                + self.format_number.format(data["stats"]["darkZoneXp"])
                + "\n"
            )
            generalInfo += (
                "Commendation Score: " + str(data["stats"]["commendationScore"]) + "\n"
            )
            generalInfo += (
                "Latest Gearscore: " + str(data["stats"]["latestGearScore"]) + "\n"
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
                + self.format_number.format(data["combat"]["criticalHitsPerHour"])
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
                + self.format_number.format(data["combat"]["percentageOfHeadshots"])
                + "%\n"
            )
            analysis += (
                "Bodyshot Percentage: "
                + self.format_number.format(data["combat"]["percentageOfBodyshots"])
                + "%\n"
            )
            analysis += "BS to HS Ratio: " + str(data["combat"]["bsToHsRatio"]) + "\n"
            analysis += "HS to BS Ratio: " + str(data["combat"]["hsToBsRatio"]) + "\n"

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
            embed.title = player["data"]["username"] + "'s avatar"
            embed.set_image(url=data["avatarUrl"])
            embed.set_footer(text="ISAC v2")

            await self.response.send(embed)

            general = discord.Embed(
                title="Player information",
                description="Showcases various player stats.",
                color=embed_color,
            )

            general.set_footer(text="ISAC v2")

            general.add_field(name="Platform", value=friendly_platform, inline=False)
            general.add_field(
                name="Days until username change",
                value=data["usernameChangeWhen"],
                inline=False,
            )
            general.add_field(
                name="Profile Searches",
                value=DiscordLog.countProfileSearches(data["identifier"], platform),
                inline=False,
            )

            if is_dm(self.ctx):
                general.add_field(name="Nicknames", value=nicknameList, inline=False)
            else:
                general.add_field(
                    name="Nicknames", value="```Unavailable.```", inline=False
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
            general.add_field(name="Combat Information", value=combatInfo, inline=False)
            general.add_field(name="Combat Analysis", value=analysis, inline=False)
            await self.response.send(general)

            accounts_embed = discord.Embed(
                title="Accounts",
                description="Will list all indexed accounts up to date. This list has local account\nindex equivalents.",
                colour=embed_color,
            )
            if is_dm(self.ctx):
                accounts_embed.add_field(
                    name="Username List", value=f"```{accounts}```", inline=False
                )
            else:
                accounts_embed.add_field(
                    name="Username List",
                    value=f"```Run in DMs in order to see this.```",
                    inline=False,
                )

            accounts_embed.set_footer(text="ISAC v2")
            await self.response.send(accounts_embed)

            legacy_accounts_embed = discord.Embed(
                title="Legacy / Pre-ISAC Accounts",
                description="Will list accounts pulled from external sources. Simply a username\nhistory, without local equivalents.",
                colour=embed_color,
            )
            if is_dm(self.ctx):
                legacy_accounts_embed.add_field(
                    name="Username List", value=f"```{legacy}```", inline=False
                )
            else:
                legacy_accounts_embed.add_field(
                    name="Username List",
                    value=f"```Run in DMs in order to see this.```",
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
                    embed.add_field(name="Link " + str(i), value=link, inline=False)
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
                "```Unable to query data. " + player["error"] + "```"
            )
