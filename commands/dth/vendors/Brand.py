import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class Brand:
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
        if not self.input_arguments["brand"] or len(self.input_arguments["brand"]) < 3:
            await self.response.send(
                "```The brand name must be at least 3 characters long.```"
            )
            return

        keyword = self.input_arguments["brand"]

        # handle spaces using []
        arg_input = list(self.args)
        encapsulated = False
        if len(arg_input):
            for arg in arg_input:
                if "[" in arg:
                    encapsulated = True

        if encapsulated:
            keyword = keyword.replace("_", " ")

        scout = self.vendorReset.searchGearText(None, keyword)

        if "found-gear" in scout and scout["found-gear"]:
            # log = Log(self.bot, self.ctx, 'searching:[' + keyword + ']', 'vendors', 'Global')
            # await log.log()

            results = scout["found-gear"]
            gear = discord.Embed(
                title="Gear containing the brand: " + keyword,
                description="".join(results),
                color=discord.Color.green(),
            )
            await self.response.send(gear)
        else:
            await self.response.send(
                "```No gear found for the brand: " + keyword + "```"
            )
