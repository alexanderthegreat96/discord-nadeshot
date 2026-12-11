from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.IsacApi import IsacApiWrapper
from utils.format_number import FormatNumber

import discord
from typing import Optional


class Stats:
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
        self.format_number: FormatNumber = FormatNumber()

    def generate_platform_embeds(self, db_stats):
        platform_configurations = [
            {
                "key": "uplay",
                "friendly_name": "PC / Ubisoft Connect",
                "color": discord.Color.blue(),
            },
            {
                "key": "xbl",
                "friendly_name": "XBOX LIVE",
                "color": discord.Color.dark_green(),
            },
            {
                "key": "psn",
                "friendly_name": "Playstation Network",
                "color": discord.Color.dark_blue(),
            },
        ]

        embeds = []

        for platform_config in platform_configurations:
            platform_key = platform_config["key"]
            friendly_platform = platform_config["friendly_name"]
            embed_color = platform_config["color"]

            # Get platform stats
            stats = db_stats["data"].get(platform_key, {})

            # Create embed
            embed = discord.Embed(
                title=f"Database Statistics - {friendly_platform}",
                description="Overview of player records and related statistics.",
                color=embed_color,
            )

            embed.add_field(
                name=f"**{friendly_platform}**",
                value=(
                    f"```Player Records: {self.format_number.format(stats.get('player_records', 0))}\n"
                    f"PvP Players: {self.format_number.format(stats.get('pvp_players', 0))}\n"
                    f"PvE Players: {self.format_number.format(stats.get('pve_players', 0))}\n"
                    f"Cheaters: {self.format_number.format(stats.get('cheaters', 0))}\n"
                    f"Comments: {self.format_number.format(stats.get('comments', 0))}\n"
                    f"Nicknames: {self.format_number.format(stats.get('nicknames', 0))}\n"
                    f"Custom Merits: {self.format_number.format(stats.get('custom_merits', 0))}```"
                ),
                inline=False,
            )

            embed.set_footer(text="ISAC v2")
            embeds.append(embed)

        return embeds

    async def main(self) -> None:
        db_stats: dict = self.isac_api.retrieve_stats()

        if not db_stats["status"]:
            await self.response.send(
                "```There was an issue retrieving database statistics.```"
            )
            return

        embeds = self.generate_platform_embeds(db_stats)
        if not embeds:
            await self.response.send("```Unable to generate stats embeds.```")
            return

        for embed in embeds:
            await self.response.send(embed)
