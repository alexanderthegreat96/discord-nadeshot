from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from utils.guild_wrapper import GuildWrapper
from utils.helpers import is_dm
import discord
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
        self.guild_wrapper: GuildWrapper = GuildWrapper(ctx.guild)

    def helpEmbed(self):
        helpEmbed = discord.Embed(
            title="ISAC v2",
            description="Showcases how to use the command line.",
            color=discord.Color.blue(),
        )
        helpEmbed.add_field(
            name="/dth faq",
            value="```New here? Start with this one.```"
            "```What ISAC v2 is, what it can do and how to get started,\n"
            "grouped by what you are actually trying to accomplish.\n"
            "Usage:\n"
            "/dth faq\n"
            "```",
            inline=False,
        )
        helpEmbed.add_field(
            name="/dth rules",
            value="```The rules that govern ISAC and everything it tracks.```"
            "```Tracking, flags, reporting, boosted accounts and\n"
            "reputation recovery.\n"
            "Usage:\n"
            "/dth rules\n"
            "```",
            inline=False,
        )
        helpEmbed.add_field(
            name="/dth stats", value="```Showcases database stats```", inline=False
        )
        helpEmbed.add_field(
            name="/dth info",
            value="```Showcases user / server subscription information.```",
            inline=False,
        )
        helpEmbed.add_field(
            name="/dth merits",
            value="```Showcases auto-assigned merits based on player stats.```",
            inline=False,
        )
        helpEmbed.add_field(
            name="/dth custom-merits",
            value="```Showcases manually assigned merits by the ISAC Staff```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth track",
            value="```Uses the Core API for pulling player data ```"
            "```Usage:\n"
            "/dth track <username> (defaults to uplay)  \n"
            "/dth track psn <username>   \n"
            "/dth track xbox <username> / [username with spaces] \n"
            "Example:\n"
            " - /dth track hackologist\n"
            "IMPORTANT:\n"
            " - DO NOT USE [] unless the username contains spaces. This happens normally on xbox.\n"
            " - You may use the flag: --use-ai, at the end of your query. (Show AI Anti-Cheat Response)\n"
            " - ex: /dth track somedude123 --use-ai"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth anti-cheat",
            value="```Uses the ISAC Neural Net to compute if someone is cheating.```"
            "```Usage:\n"
            "/dth anti-cheat <username> (defaults to uplay)  \n"
            "/dth anti-cheat psn <username>   \n"
            "/dth anti-cheat xbox <username> / [username with spaces] \n"
            "Example:\n"
            " - /dth anti-cheat hackologist\n"
            " - /dth anti-cheat xbox plumconch836\n"
            " - /dth anti-cheat xbox [im a player]\n"
            " - /dth anti-cheat psn panicpani\n"
            "IMPORTANT:\n"
            " - DO NOT USE [] unless the username contains spaces. This happens normally on xbox."
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth search",
            value="```Uses the Core API for searching players ```"
            "```Usage:\n"
            "/dth search <keyword> (defaults to uplay) \n"
            "/dth search psn <keyword>   \n"
            "/dth search xbox <keyword / [key word with spaces]>   \n"
            "Example:\n"
            "/dth search pc hack"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth me",
            value="```Queries your account data based on your discord profile ```"
            "```Usage:\n"
            "/dth me (defaults to the latest profile)\n"
            "/dth me pc\n"
            "/dth me psn \n"
            "/dth me xbox  \n"
            "Example:\n"
            "/dth me"
            "/dth me --use-ai"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth ubisoft-report help",
            value="```Uses the available data to submit a ubisoft cheater report.```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth register",
            value="```Profile Registration System for ISAC ```"
            "```Usage:\n"
            "/dth register help\n"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth un-register",
            value="```Remove your existing profile on a specific platform. ```"
            "```Usage:\n"
            "/dth un-register help\n"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth profiles",
            value="```Will list all of your existing profiles. ```"
            "```Usage:\n"
            "/dth profiles\n"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth vendors",
            value="```Vendor searching, filtering and browsing. ```"
            "```Usage:\n"
            "/dth vendors help\n"
            "```",
            inline=False,
        )
        
        helpEmbed.add_field(
            name="/dth analyze",
            value="```Performs static analysis over a range of indexed accounts. ```"
            "```Usage:\n"
            "/dth analyze help\n"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth history",
            value="```Will return your track history. Using it in DMs will return your global history.\nUsing it in server will return the server history.```"
            "```Usage:\n"
            "/dth history help\n"
            "```",
            inline=False,
        )

        helpEmbed.add_field(
            name="/dth proto",
            value="```Daily Escalation Target Loot data powered by ProtoTrack.gg```"
            "```Usage:\n"
            "/dth proto                      — current rotation\n"
            "/dth proto date YYYY-MM-DD      — specific archived date\n"
            "/dth proto history              — last 7 recorded rotations\n"
            "/dth proto stats                — all-time loot statistics\n"
            "/dth proto stats <key>          — stats for a specific item\n"
            "/dth proto stats help           — all searchable loot items\n"
            "/dth proto help                 — detailed usage\n"
            "```",
            inline=False,
        )

        if (
            not is_dm(self.ctx)
            and self.discord_user.user_id == self.guild_wrapper.get_owner().id
        ):
            helpEmbed.add_field(
                name="/dth set-cheaters-channel",
                value="```Sets the notification channel in the specified server for Latest Cheater Notification.```"
                "```Usage:\n"
                "/dth set-cheaters-channel help\n"
                "```",
                inline=False,
            )

            helpEmbed.add_field(
                name="/dth set-daily-loot-channel",
                value="```Sets the notification channel in the specified server for the Daily Targeted Loot Notification.```"
                "```Usage:\n"
                "/dth set-daily-loot-channel help\n"
                "```",
                inline=False,
            )
        return helpEmbed

    async def main(self) -> None:
        await self.response.send(self.helpEmbed())
