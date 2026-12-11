import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class Talent:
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
        keyword = self.input_arguments["talent"]

        # handle spaces using []
        arg_input = list(self.args)
        encapsulated = False
        if len(arg_input):
            for arg in arg_input:
                if "[" in arg:
                    encapsulated = True

        if encapsulated:
            keyword = keyword.replace("_", " ")

        scout = self.vendorReset.searchGearText(None, None, None, keyword)

        # log = Log(self.bot, self.ctx, 'talent-search:[' + keyword + ']', 'vendors', 'Global')
        # await log.log()

        if "found-gear" in scout and scout["found-gear"]:
            results = scout["found-gear"]
            gear = discord.Embed(
                title="Gear with talent: " + keyword,
                description="".join(results),
                color=discord.Color.green(),
            )
            await self.response.send(gear)
        else:
            await self.response.send(
                "```Unable to find gear based on the talent you provided.```"
            )

        if "found-weapons" in scout and scout["found-weapons"]:
            results = scout["found-weapons"]
            gear = discord.Embed(
                title="Weapons with talent: " + keyword,
                description="".join(results),
                color=discord.Color.red(),
            )
            await self.response.send(gear)
        else:
            await self.response.send(
                "```Unable to find weapons based on the talent you provided.```"
            )
