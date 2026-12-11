import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class Help:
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
        vendorsHelpEmbed = discord.Embed(
            title="ISAC v2 Vendors",
            description="Showcases usage for the vendors command.",
            color=discord.Color.blue(),
        )
        help = "/dth vendors must-buy (lists named and dz exclusives) \n"
        help += (
            "/dth vendors white-house gear/mods/weapons (lists items in white house) \n"
        )
        help += "/dth vendors countdown gear/mods/weapons (lists items in countdown vendor) \n"
        help += "/dth vendors theater gear/mods/weapons (lists items in the theater vendor) \n"
        help += "/dth vendors campus gear/mods/weapons (lists items at the campus) \n"
        help += "/dth vendors haven gear/mods/weapons (lists items in haven) \n"
        help += "/dth vendors benitez gear/mods/weapons (lists items at roy benitez) \n"
        help += (
            "/dth vendors dz-east gear/mods/weapons (lists items in dz east vendor) \n"
        )
        help += (
            "/dth vendors dz-west gear/mods/weapons (lists items in dz west vendor) \n"
        )
        help += "/dth vendors dz-south gear/mods/weapons (lists items in dz south vendor) \n"
        help += (
            "/dth vendors cassie gear/mods/weapons (lists items at cassie mendoza) \n"
        )
        help += (
            "/dth vendors clan gear/mods/weapons (lists items at the clan vendor) \n"
        )
        help += "/dth vendors castle gear/mods/weapons (lists items at castle settlement) \n"

        vendorsHelpEmbed.add_field(
            name="Basic Commands:", value="```" + help + "```", inline=False
        )
        vendorsHelpEmbed.add_field(
            name="Advanced Commands:",
            value="Commands that help find and filter results based on your query.",
            inline=False,
        )
        vendorsHelpEmbed.add_field(
            name="- /dth vendors search",
            value="```Runs a global search for gear and weapons based on your input\n"
            "Example:\n"
            "/dth vendors search everyday\n"
            "/dth vendors search [everyday carrier] \n```",
            inline=False,
        )
        vendorsHelpEmbed.add_field(
            name="- /dth vendors slot",
            value="```Lists gear belonging to a certain category\n"
            "Possible values:\n"
            "- backpack\n- chest\n- kneepads\n- mask\n- gloves\n- holster\n"
            "Example:\n"
            "/dth vendors slot backpack```",
            inline=False,
        )
        vendorsHelpEmbed.add_field(
            name="- /dth vendors talent",
            value="```Searches for gear & weapons containing a certain talent\n"
            "Example:\n"
            "/dth vendors talent efficient\n"
            "/dth vendors talent [adrenaline rush]```",
            inline=False,
        )
        vendorsHelpEmbed.add_field(
            name="- /dth vendors brand",
            value="```Searches for gear belonging to a certain brand\n"
            "Example:\n"
            "/dth vendors brand golan\n"
            "/dth vendors brand [Golan Gear]```",
            inline=False,
        )
        vendorsHelpEmbed.add_field(
            name="- /dth vendors mods",
            value="```Searches for mods in all vendors\n"
            "Example:\n"
            "/dth vendors mods resistance\n"
            "/dth vendors mods [bleed resistance]```",
            inline=False,
        )

        # help = "```Command /dth vendors \n"
        # help += "Basic Usage: \n"
        # help += "/dth vendors must-buy (lists named and dz exclusives) \n"
        # help += "/dth vendors whitehouse gear/mods/weapons (lists items in white house) \n"
        # help += "/dth vendors countdown gear/mods/weapons (lists items in countdown vendor) \n"
        # help += "/dth vendors theater gear/mods/weapons (lists items in the theater vendor) \n"
        # help += "/dth vendors campus gear/mods/weapons (lists items at the campus) \n"
        # help += "/dth vendors haven gear/mods/weapons (lists items in haven) \n"
        # help += "/dth vendors benitez gear/mods/weapons (lists items at roy benitez) \n"
        # help += "/dth vendors dz-east gear/mods/weapons (lists items in dz east vendor) \n"
        # help += "/dth vendors dz-west gear/mods/weapons (lists items in dz west vendor) \n"
        # help += "/dth vendors dz-south gear/mods/weapons (lists items in dz south vendor) \n"
        # help += "/dth vendors cassie gear/mods/weapons (lists items at cassie mendoza) \n"
        # help += "/dth vendors clan gear/mods/weapons (lists items at cassie mendoza) \n"
        # help += "/dth vendors castle gear/mods/weapons (lists items at castle settlement) \n"
        # help += "Searching Gear & Weapons:\n"
        # help += "/dth vendors search <keyword> (searches the vendors for specified gear/weapon by name) \n"
        # help += "/dth vendors slot backpack/chest/kneepads/gloves/mask (based on category)\n"
        # help += "/dth vendors talent your-talent / \"your full talent name\" <- when providing a full talent name, encapsulate within quotes \n"
        # help += "/dth vendors brand your-brand / \"your full brand name\" <- when providing a full brand name, encapsulate within quotes \n"
        # help += "```"
        await self.response.send(vendorsHelpEmbed)
