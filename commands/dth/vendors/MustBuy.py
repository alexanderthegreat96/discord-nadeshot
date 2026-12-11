import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class MustBuy:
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
        scout = self.vendorReset.scoutVendorsText()
        items = scout["must-buy-gear"]
        brands = scout["must-buy-brands"]
        weapons = scout["must-buy-weapons"]

        if items:
            gear = discord.Embed(
                title="Must Buy Gear",
                description="".join(items),
                color=discord.Color.green(),
            )
            await self.response.send(gear)
        else:
            await self.ctx.channel.send("``` No rare gear found. ```")
        if brands:
            gear = discord.Embed(
                title="Must Buy Brands",
                description="".join(brands),
                color=discord.Color.blue(),
            )
            await self.response.send(gear)
        else:
            await self.ctx.channel.send("``` No rare brands found. ```")

        if weapons:
            gear = discord.Embed(
                title="Must Buy Weapons",
                description="".join(weapons),
                color=discord.Color.red(),
            )
            await self.response.send(gear)

        else:
            await self.ctx.channel.send("``` No rare weapons found. ```")

        # log = Log(self.bot, self.ctx, 'must-buy', 'vendors', 'Global')
        # await log.log()
