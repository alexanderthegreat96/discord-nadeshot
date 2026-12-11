import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from utils.helpers import is_present_in
from typing import Optional


class Haven:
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
        if not is_present_in(self.input_arguments, ["gear", "weapons", "mods"]):
            await self.response.send(
                "```No gear type provided.\n"
                "Valid Gear Types:\n"
                "- gear\n"
                "- weapons\n"
                "- mods\n"
                "Example:\n"
                "/dth vendors haven gear\n"
                "Please run [/dth vendors help]```"
            )

        if "gear" in self.input_arguments:
            gear = self.vendorReset.gearText()
            if "error" not in gear:
                if gear["Haven"]:
                    # log = Log(self.bot, self.ctx, 'haven-gear', 'vendors', 'Global')
                    # await log.log()

                    gear = discord.Embed(
                        title="Haven Gear",
                        description="".join(gear["Haven"]),
                        color=discord.Color.green(),
                    )
                    await self.response.send(gear)
                else:
                    await self.response.send("``` Vendor is closed or empty ```")
            else:
                await self.response.send("``` " + gear["error"] + " ```")

        if "mods" in self.input_arguments:
            mods = self.vendorReset.modsText()
            if "error" not in mods:
                if mods["Haven"]:
                    # log = Log(self.bot, self.ctx, 'haven-mods', 'vendors', 'Global')
                    # await log.log()

                    gear = discord.Embed(
                        title="Haven Mods",
                        description="".join(mods["Haven"]),
                        color=discord.Color.purple(),
                    )
                    await self.response.send(gear)
                else:
                    await self.response.send("``` Vendor is closed or empty ```")
            else:
                await self.response.send("``` " + mods["error"] + " ```")

        if "weapons" in self.input_arguments:
            weapons = self.vendorReset.weaponsText()
            if "error" not in weapons:
                if weapons["Haven"]:
                    # log = Log(self.bot, self.ctx, 'haven-weapons', 'vendors', 'Global')
                    # await log.log()

                    gear = discord.Embed(
                        title="Haven Weapons",
                        description="".join(weapons["Haven"]),
                        color=discord.Color.red(),
                    )
                    await self.response.send(gear)
                else:
                    await self.response.send("``` Vendor is closed or empty ```")
            else:
                await self.response.send("``` " + weapons["error"] + " ```")
