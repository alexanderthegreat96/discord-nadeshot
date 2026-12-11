import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class Slot:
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
        self.vendorReset = VendorReset()

    async def main(self):
        keyword = self.input_arguments["slot"]

        if keyword in ["chest", "backpack", "kneepads", "gloves", "holster", "mask"]:
            scout = self.vendorReset.searchGearText(None, None, keyword)

            if "category" in scout and scout["category"][keyword]:
                # log = Log(self.bot, self.ctx, 'listing-slot:[' + keyword + ']', 'vendors', 'Global')
                # await log.log()

                results = scout["category"][keyword]

                gear = discord.Embed(
                    title="Listing gear for slot: " + keyword,
                    description="".join(results),
                    color=discord.Color.green(),
                )
                await self.response.send(gear)

            else:
                await self.response.send(
                    "```Unable to find gear for the slot you provided.```"
                )
        else:
            await self.response.send(
                "```Valid slots include: chest, backpack, kneepads, gloves, holster and mask.```"
            )
