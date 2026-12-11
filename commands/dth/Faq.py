from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from utils.guild_wrapper import GuildWrapper
from utils.helpers import is_dm
import discord
from typing import Optional


class Faq:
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

    def is_server_owner(self) -> bool:
        if is_dm(self.ctx):
            return False

        owner = self.guild_wrapper.get_owner()
        if owner is None:
            return False

        return self.discord_user.user_id == owner.id

    def aboutEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="ISAC v2 — Frequently Asked Questions",
            description=(
                "**ISAC v2** is a player intelligence bot for *The Division 2*.\n"
                "It indexes accounts, tracks their progression over time, flags "
                "suspicious players through a neural net and keeps you up to date "
                "with vendors and daily targeted loot.\n\n"
                "Everything below answers the **what** and the **why**.\n"
                "For the exact syntax of any command, run `/dth help` or "
                "`/dth <command> help`."
            ),
            color=discord.Color.blue(),
        )

        embed.add_field(
            name="❓ How do I get started?",
            value="```Three steps:\n"
            "1. /dth register help — bind your in-game account\n"
            "2. /dth me — pull your own profile\n"
            "3. /dth track <player> — look anybody else up\n"
            "Step one is not optional. The lookup commands are\n"
            "profile-gated and will refuse to run until you have one.```",
            inline=False,
        )

        embed.add_field(
            name="❓ Do I need a profile or a subscription?",
            value="```A registered profile is required for:\n"
            "/dth track, /dth search, /dth history, /dth analyze,\n"
            "/dth anti-cheat, /dth me, /dth profiles, /dth un-register\n"
            "All of those also need an active subscription, except\n"
            "/dth me, /dth profiles and /dth un-register.\n"
            "In a server the subscription checked is the server's.\n"
            "In DMs it is your own.\n"
            "Free for everyone:\n"
            "/dth vendors, /dth proto, /dth merits, /dth custom-merits,\n"
            "/dth stats, /dth info, /dth ubisoft-report, /dth help, /dth faq```",
            inline=False,
        )

        embed.add_field(
            name="❓ Which platforms are supported?",
            value="```pc (Ubisoft Connect), psn and xbox.\n"
            "PC is always the default when you omit the platform.\n"
            "Example:\n"
            " - /dth track somedude123 -> pc\n"
            " - /dth track psn somedude123 -> playstation\n"
            " - /dth track xbox somedude123 -> xbox```",
            inline=False,
        )

        embed.add_field(
            name="❓ My username has spaces in it. Now what?",
            value="```Wrap it in square brackets. This is common on xbox.\n"
            "Example:\n"
            " - /dth track xbox [im a player]\n"
            "Do NOT use [] if your name has no spaces.```",
            inline=False,
        )

        embed.add_field(
            name="❓ What does --use-ai do?",
            value="```It appends the AI Anti-Cheat verdict to a lookup.\n"
            "Works on both [/dth track] and [/dth me].\n"
            "Example:\n"
            " - /dth track somedude123 --use-ai```",
            inline=False,
        )

        embed.set_footer(text="ISAC v2")
        return embed

    def capabilitiesEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="What can ISAC v2 do?",
            description=(
                "Every command is grouped by what it is actually for.\n"
                "Run `/dth <command> help` for the full usage of any of them."
            ),
            color=discord.Color.green(),
        )

        embed.add_field(
            name="🔎 Looking players up",
            value="```/dth track <player> — full profile, stats and progression\n"
            "/dth search <keyword> — find accounts in the database\n"
            "/dth me — your own registered profile\n"
            "/dth history — your lookups from the last 72 hours```",
            inline=False,
        )

        embed.add_field(
            name="🛡️ Catching cheaters",
            value="```/dth anti-cheat <player> — ISAC Neural Net legitimacy check\n"
            "/dth analyze — statistical analysis of account history\n"
            "/dth ubisoft-report — submit a cheater report to Ubisoft\n"
            "Lookups also accept --use-ai for an inline machine learning verdict.```",
            inline=False,
        )

        embed.add_field(
            name="👤 Your profile",
            value="```/dth register — bind an in-game account to your discord\n"
            "/dth un-register — unbind an account from a platform\n"
            "/dth profiles — list every profile you created\n"
            "One account per platform, so three profiles maximum.```",
            inline=False,
        )

        embed.add_field(
            name="🏅 Merits",
            value="```/dth merits — auto-assigned by the system, global\n"
            "/dth custom-merits — hand-assigned by ISAC Staff, per platform```",
            inline=False,
        )

        embed.add_field(
            name="🛒 Vendors & loot",
            value="```/dth vendors help — vendors, slots, brands, talents\n"
            "/dth vendors search <query> — one query across all vendors\n"
            "/dth proto — daily targeted loot (ProtoTrack.gg)```",
            inline=False,
        )

        embed.add_field(
            name="📊 Bot & database",
            value="```/dth stats — database statistics from the Core API\n"
            "/dth info — your subscription and this server's information\n"
            "/dth help — the full command line reference```",
            inline=False,
        )

        embed.set_footer(text="ISAC v2")
        return embed

    def goodToKnowEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="Good to know",
            description="The small details that save you a support ticket.",
            color=discord.Color.gold(),
        )

        embed.add_field(
            name="❓ Where does the data come from?",
            value="```Player data comes from the ISAC Core API, which indexes\n"
            "accounts continuously. Cheat predictions are produced by the\n"
            "ISAC Neural Net. Daily targeted loot comes from ProtoTrack.gg.```",
            inline=False,
        )

        embed.add_field(
            name="❓ Why is my track history empty?",
            value="```[/dth history] only keeps the last 72 hours and resets\n"
            "on that same cycle.\n"
            "In DMs it returns your global history.\n"
            "In a server it returns that server's history.```",
            inline=False,
        )

        embed.add_field(
            name="❓ Can I use ISAC in DMs?",
            value="```Yes, and some commands return more there, such as\n"
            "[/dth me] and [/dth history].\n"
            "Two things change in DMs:\n"
            " - the subscription check uses your own subscription\n"
            "   instead of the server's\n"
            " - the server owner commands have no server to act on```",
            inline=False,
        )

        embed.add_field(
            name="❓ A command rejected my input. Why?",
            value="```Almost always one of these:\n"
            " - the platform was misspelled (use pc, psn or xbox)\n"
            " - a name with spaces was not wrapped in []\n"
            " - a required argument was missing\n"
            " - you have no profile, or no active subscription\n"
            "The last two answer back with their own embed telling you\n"
            "exactly which one it was.\n"
            "Run [/dth <command> help] to see the expected arguments.```",
            inline=False,
        )

        if self.is_server_owner():
            embed.add_field(
                name="👑 Server owner only",
                value="```/dth set-cheaters-channel — where [Latest Cheater] notification lands\n"
                "/dth set-daily-loot-channel — where daily loot notification lands\n"
                "Run either with [help] for the usage.```",
                inline=False,
            )

        embed.set_footer(text="ISAC v2")
        return embed

    async def main(self) -> None:
        await self.response.send(self.aboutEmbed())
        await self.response.send(self.capabilitiesEmbed())
        await self.response.send(self.goodToKnowEmbed())
