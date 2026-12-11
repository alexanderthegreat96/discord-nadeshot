import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from utils.helpers import is_present_in
from typing import Optional


class Clan:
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
                "/dth vendors clan gear\n"
                "Please run [/dth vendors help]```"
            )

        if "gear" in self.input_arguments:
            gear = self.vendorReset.gearText()
            if "error" not in gear:
                if gear["Clan"]:
                    # log = Log(self.bot, self.ctx, 'clan-gear', 'vendors', 'Global')
                    # await log.log()

                    gear = discord.Embed(
                        title="Clan Gear",
                        description="".join(gear["Clan"]),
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
                if mods["Clan"]:
                    # log = Log(self.bot, self.ctx, 'clan-mods', 'vendors', 'Global')
                    # await log.log()

                    gear = discord.Embed(
                        title="Clan Mods",
                        description="".join(mods["Clan"]),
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
                if weapons["Clan"]:
                    # log = Log(self.bot, self.ctx, 'clan-weapons', 'vendors', 'Global')
                    # await log.log()

                    gear = discord.Embed(
                        title="Clan Weapons",
                        description="".join(weapons["Clan"]),
                        color=discord.Color.red(),
                    )
                    await self.response.send(gear)
                else:
                    await self.response.send("``` Vendor is closed or empty ```")
            else:
                await self.response.send("``` " + weapons["error"] + " ```")
