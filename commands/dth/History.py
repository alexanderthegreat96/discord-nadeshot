from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.TrackHistory import TrackHistory
from services.PublishLog import PublishLog
import discord
from utils.helpers import calculate_time_lapse
from typing import Optional


class History:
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
        self.publish_log: PublishLog = PublishLog()

    async def main(self) -> None:
        if "help" in self.args:
            helpEmbed = discord.Embed(
                title="ISAC v2 Helper",
                description="Showcases how to use the command line.",
                color=discord.Color.red(),
            )
            helpEmbed.add_field(
                name="/dth history",
                value="```Stores your track history for the last 72 hours.```\n"
                "```Usage:\n"
                "/dth history (defaults to uplay)\n"
                "/dth history pc\n"
                "/dth history psn (Playstation)\n"
                "/dth history xbox (Xbox)```\n"
                "```Example:\n"
                "/dth history\n"
                "/dth history pc\n"
                "/dth history xbox\n"
                "/dth history psn"
                "```",
                inline=False,
            )

            await self.response.send(helpEmbed)
            return

        embed_color = None

        if "psn" in self.input_arguments and self.input_arguments["psn"] is not None:
            embed_color = discord.Color.dark_blue()
            platform = "psn"
            platform_text = "Playstation Network"
        elif (
            "xbox" in self.input_arguments and self.input_arguments["xbox"] is not None
        ):
            embed_color = discord.Color.dark_green()
            platform = "xbl"
            platform_text = "XBOX Live"
        elif "pc" in self.input_arguments and self.input_arguments["pc"] is not None:
            embed_color = discord.Color.blue()
            platform = "uplay"
            platform_text = "PC / Ubisoft Connect"
        else:
            embed_color = discord.Color.blue()
            platform = "uplay"
            platform_text = "PC / Ubisoft Connect"

        if not platform and not platform_text:
            await self.response.send(
                "```Cannot display track history. Missing: platform | query```"
            )
            return

        track_history: TrackHistory = TrackHistory(self.discord_user.user_id, platform)
        history: list = track_history.get_history()
        if len(history) < 1:
            await self.response.send(
                f"```Your track history for: {platform_text} is empty. You should track someone on this platform.```"
            )

        embeds = []

        for i in range(0, len(history), 5):
            embed = discord.Embed(
                title="ISAC v2 - Track History",
                description=f"Your last {len(history)} searches on {platform_text}.",
                color=embed_color,
            )
            for item in history[i : i + 5]:
                item_values = f"Username: {item.get('username')}\n"
                item_values += f"When: {calculate_time_lapse(item.get('tracked_at'))}\n"

                if item.get("is_cheater") and not item.get("is_boosted"):
                    item_values += "Account Type: Cheater\n"
                    accounts = item.get("accounts", [])
                    if accounts:
                        item_values += f"Username History: {', '.join(accounts)}\n"
                elif item.get("is_cheater") and item.get("is_boosted"):
                    item_values += "Account Type: Boosted Account\n"
                else:
                    if item.get("is_cheater_companion"):
                        item_values += "Account Type: Cheater Companion\n"
                        accounts = item.get("accounts", [])
                        if accounts:
                            item_values += f"Username History: {', '.join(accounts)}\n"
                    else:
                        item_values += "Account Type: Regular Account\n"

                embed.add_field(
                    name=item.get("username", "Unknown"),
                    value=f"```{item_values}```",
                    inline=False,
                )
            embeds.append(embed)

        for embed in embeds:
            await self.response.send(embed)
