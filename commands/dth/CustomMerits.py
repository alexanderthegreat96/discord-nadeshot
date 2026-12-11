from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.IsacApi import IsacApiWrapper
import discord
from typing import Optional


class CustomMerits:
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
            friendly_platform = "PC / Ubisoft Connect"
            platform = "uplay"

        custom_merits: dict = self.isac_api.set_platform(
            platform
        ).retrieve_custom_merits()

        if not custom_merits["status"]:
            await self.response.send("```Unable to retrieve custom merits.```")
            return

        merits = custom_merits.get("merits", [])
        if not merits:
            embed = discord.Embed(
                title=f"Custom Merits ({friendly_platform})",
                description="No custom merits available.",
                color=embed_color,
            )
            await self.response.send(embed)
            return

        chunks = [merits[i : i + 25] for i in range(0, len(merits), 25)]

        for idx, chunk in enumerate(chunks):
            embed = discord.Embed(
                title=f"Custom Merits ({friendly_platform}) - Page {idx + 1}/{len(chunks)}",
                description="Here are the custom merits available for everyone:",
                color=embed_color,
            )
            for merit in chunk:
                merit_name = merit.get("value", "Unknown Merit")
                merit_key = merit.get("key", "Unknown Key")
                embed.add_field(
                    name=merit_name,
                    value=f"{merit_key}",
                    inline=False,
                )
            embed.set_footer(text="ISAC v2")
            await self.response.send(embed)
