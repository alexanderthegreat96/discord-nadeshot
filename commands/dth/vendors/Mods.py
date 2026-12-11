import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class Mods:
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
        keyword = self.input_arguments["mods"]

        # handle spaces using []
        arg_input = list(self.args)
        encapsulated = False
        if len(arg_input):
            for arg in arg_input:
                if "[" in arg:
                    encapsulated = True

        if encapsulated:
            keyword = keyword.replace("_", " ")

        scout = self.vendorReset.searchModText(keyword)

        if "found-mods" in scout and scout["found-mods"]:
            # log = Log(self.bot, self.ctx, 'searching:[' + keyword + ']', 'vendors', 'Mods')
            # await log.log()

            results = scout["found-mods"]
            mods = discord.Embed(
                title="Mods for: " + keyword,
                description="".join(results),
                color=discord.Color.purple(),
            )
            await self.response.send(mods)
        else:
            await self.response.send(
                "```No mods found for the keyword: " + keyword + "```"
            )
