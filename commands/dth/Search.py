from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from utils.user_info import UserInfo
from services.IsacApi import IsacApiWrapper
from factory.LogFactory import LogFactory
import discord
from utils.helpers import is_dm, encapsulate
from typing import Optional


class Search:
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
        self.isac_api: IsacApiWrapper = IsacApiWrapper()

    def chunk_it(self, seq, num):
        avg = len(seq) / float(num)
        out = []
        last = 0.0

        while last < len(seq):
            out.append(seq[int(last) : int(last + avg)])
            last += avg

        return out

    def reshape(self, lst, n):
        return [lst[i * n : (i + 1) * n] for i in range(len(lst) // n)]

    def split_array(self, arr, x):
        subarrays = []
        length = len(arr)
        start = 0
        while start < length:
            subarrays.append(arr[start : start + x])
            start += x
        return subarrays

    def should_global_search(self):
        if is_dm(self.ctx) and self.user_info.is_staff():
            return True

        return False

    async def main(self) -> None:
        if not self.input_arguments["search"]:
            await self.response.send(
                "```Failed to provide any command arguments. Refer to [/dth search help] for more information.```"
            )
            return

        if "help" in self.args:
            helpEmbed = discord.Embed(
                title="ISAC v2 Helper",
                description="Showcases how to use the command line.",
                color=discord.Color.red(),
            )
            helpEmbed.add_field(
                name="/dth search",
                value="```Uses the core API for searching player data ```\n"
                "```Usage:\n"
                "/dth search <keyword> (defaults to Uplay)\n"
                "/dth search pc <keyword>\n"
                "/dth search psn <keyword> (Playstation)\n"
                "/dth search xbox <keyword> (Xbox)```\n"
                "```IMPORTANT:\n"
                "If the username contains spaces, use [] when searching."
                "This will ensure that your input gets treated properly.```\n"
                "```Example:\n"
                "/dth search wokar\n"
                "/dth search pc hack\n"
                "/dth search xbox [username 123]\n"
                "/dth search psn username123"
                "```",
                inline=False,
            )

            await self.response.send(helpEmbed)
            return

        is_global_search: bool = self.should_global_search()
        platform = None
        platformText = None
        query = None
        embed_color = None

        if "psn" in self.input_arguments and self.input_arguments["psn"] is not None:
            embed_color = discord.Color.dark_blue()
            platform = "psn"
            platformText = "Playstation Network"
            queryPlatformText = "psn"
            query = self.input_arguments["psn"]
        elif (
            "xbox" in self.input_arguments and self.input_arguments["xbox"] is not None
        ):
            embed_color = discord.Color.dark_green()
            platform = "xbl"
            platformText = "XBOX Live"
            queryPlatformText = "xbox"
            query = self.input_arguments["xbox"]
        elif "pc" in self.input_arguments and self.input_arguments["pc"] is not None:
            embed_color = discord.Color.blue()
            platform = "uplay"
            platformText = "PC / Ubisoft Connect"
            queryPlatformText = "pc"
            query = self.input_arguments["pc"]
        else:
            embed_color = discord.Color.blue()
            platform = "uplay"
            queryPlatformText = "pc"
            platformText = "PC / Ubisoft Connect"
            query = self.input_arguments["search"]

        if not platform and not platformText and not query:
            await self.response.send(
                "```Cannot run search query. Missing: platform | query```"
            )
            return

        self.isac_api.set_platform(platform)
        query: str = encapsulate(query)

        search = discord.Embed(
            title="ISAC v2 Search Engine",
            description="Searches the local database. Uses the local database to find records "
            "on people. You may use a nickname, username or a portion of the username.",
            color=embed_color,
        )

        search.add_field(
            name="Discord Username", value=self.discord_user.username, inline=True
        )
        search.add_field(name="Platform", value=platformText, inline=True)
        search.add_field(name="Query", value="```" + query + "```", inline=False)

        if is_global_search:
            search.add_field(
                name="Included results",
                value="```All types of accounts.```",
                inline=False,
            )
        else:
            search.add_field(
                name="Included results",
                value="```Cheaters & Cheater Companion Accounts.```",
                inline=False,
            )

        search.set_footer(text="ISAC v2")

        await self.response.send(search)

        search = self.isac_api.search_players(
            keywords=query, global_search=is_global_search
        )

        if "error" in search:
            await self.response.send(
                "```No data found, try again with another keyword.```"
            )
            return

        log_type: str = "filtered-search"
        if is_global_search:
            log_type = "search"

        log_factory: LogFactory = LogFactory(
            log_type=log_type,
            command="search",
            platform=platform,
            query_str=query,
            server_id=self.discord_server.server_id,
            server_name=self.discord_server.server_name,
            user_id=self.discord_user.user_id,
            user_name=self.discord_user.username,
        )

        log_factory.log_to_database()

        results = search["results"]
        chunk = self.split_array(results, 20)

        if chunk:
            count = 0
            subcount = 0
            for page in chunk:
                count += 1
                search_results_embed = discord.Embed(
                    title="ISAC v2 Search Engine - Results - Page: " + str(count)
                    if count > 1
                    else "ISAC v2 Search Engine - Results",
                    description="Finds partial username matches in the local database based on your keywords.",
                    color=embed_color,
                )
                search_results_embed.add_field(
                    name="Notice",
                    value="You may run <track> on any of the usernames found. The system will automatically pull the latest data.",
                    inline=False,
                )
                search_results_embed.add_field(
                    name="Use",
                    value="```/dth track "
                    + queryPlatformText
                    + " <username> | [username with spaces]```",
                    inline=False,
                )

                data = "```"
                for item in page:
                    subcount += 1

                    username = item["username"]
                    nicknames = item["nicknames"]
                    customMerits = item["customMerits"]
                    isCheater = item["isCheater"]
                    isBoosted = item["isBoosted"]
                    isCheaterCompanion = item["isCheaterCompanion"]
                    nicknameList = ""

                    if nicknames:
                        nicknameList = " (" + ",".join(nicknames) + ")"

                    meritsList = ""

                    if customMerits:
                        meritsList = " (" + ",".join(customMerits) + ")"

                    cheaterString = ""

                    if isCheater and isBoosted:
                        if isBoosted:
                            cheaterString = " [boosted]"
                        else:
                            cheaterString = " [cheater]"
                    else:
                        if isBoosted:
                            cheaterString = " [boosted]"
                        if isCheater:
                            cheaterString = " [cheater]"

                    cheaterCompanionString = ""
                    if isCheaterCompanion:
                        cheaterCompanionString = " [cheater-companion]"

                    data += (
                        str(subcount)
                        + ". "
                        + username
                        + nicknameList
                        + meritsList
                        + cheaterString
                        + cheaterCompanionString
                        + "\n"
                    )

                data += "```"

                search_results_embed.add_field(name="Matches", value=data, inline=False)
                await self.response.send(search_results_embed)
        else:
            if results:
                search_results_embed = discord.Embed(
                    title="ISAC v2 Search Engine Results",
                    description="Finds partial username matches in the local database based on your keywords.",
                    color=embed_color,
                )
                search_results_embed.add_field(
                    name="Notice",
                    value="You may run <track> on any of the usernames found. The system will automatically pull the latest data.",
                    inline=False,
                )
                search_results_embed.add_field(
                    name="Use",
                    value="```/dth track " + queryPlatformText + " <username> | "
                    "[username with spaces in square brackets]```",
                    inline=False,
                )

                data = "```"

                i = 0
                for item in results:
                    i += 1
                    username = item["username"]
                    nicknames = item["nicknames"]
                    customMerits = item["customMerits"]
                    isCheater = item["isCheater"]
                    isBoosted = item["isBoosted"]
                    isCheaterCompanion = item["isCheaterCompanion"]

                    nicknameList = ""

                    if nicknames:
                        nicknameList = " (" + ",".join(nicknames) + ")"

                    meritsList = ""

                    if customMerits:
                        meritsList = " (" + ",".join(customMerits) + ")"

                    cheaterString = ""

                    if isCheater and isBoosted:
                        if isBoosted:
                            cheaterString = " [boosted]"
                        else:
                            cheaterString = " [cheater]"
                    else:
                        if isBoosted:
                            cheaterString = " [boosted]"
                        if isCheater:
                            cheaterString = " [cheater]"

                    cheaterCompanionString = ""
                    if isCheaterCompanion:
                        cheaterCompanionString = " [cheater-companion]"

                    data += (
                        str(i)
                        + ". "
                        + username
                        + nicknameList
                        + meritsList
                        + cheaterString
                        + cheaterCompanionString
                        + "\n"
                    )

                data += "```"

                search_results_embed.add_field(name="Matches", value=data, inline=False)
                await self.response.send(search_results_embed)
            else:
                await self.response.send("```No data found.```")
