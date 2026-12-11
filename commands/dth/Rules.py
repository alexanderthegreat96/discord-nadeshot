from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
import discord
from typing import Optional

TOTAL_SECTIONS: int = 5


class Rules:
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

    def sectionFooter(self, position: int) -> str:
        return f"ISAC v2 • Bot & Tracking Rules • {position}/{TOTAL_SECTIONS}"

    def botsEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="🤖 Our Bots & Commands",
            description=(
                "The rules that govern **ISAC** and everything it tracks.\n"
                "They apply to everybody using the bot, wherever you use it. "
                "Breaking them carries flags, revoked marks and bans."
            ),
            color=discord.Color.blue(),
        )
        embed.set_footer(text=self.sectionFooter(1))
        return embed

    def gameIndependenceEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="🔄 Game Independence & Mutually Exclusive Flags",
            description="Every game keeps its own record. Nothing carries over.",
            color=discord.Color.teal(),
        )

        embed.add_field(
            name="Game separation",
            value=(
                "Flags and tracking data are **mutually exclusive** between games. "
                "Data does not transfer from one game to another."
            ),
            inline=False,
        )

        embed.add_field(
            name="Example",
            value=(
                "Being flagged or caught cheating in *Division 1* does **not** "
                "automatically mean you get marked or banned in *Division 2* as "
                "well, and vice versa. Each game's record stands on its own."
            ),
            inline=False,
        )

        embed.add_field(
            name="Discord & in-game binding",
            value=(
                "Using someone else's in-game username when registering your "
                "account or binding identities is strictly prohibited and "
                "punishable by a ban. Do not do that."
            ),
            inline=False,
        )

        embed.set_footer(text=self.sectionFooter(2))
        return embed

    def reportingEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="🎥 Cheater Reporting & Evidence",
            description="Bring proof, and do not keep queuing with known cheaters.",
            color=discord.Color.orange(),
        )

        embed.add_field(
            name="Unflagged cheaters",
            value=(
                "Report them using solid proof, meaning a Streamable or YouTube "
                "video."
            ),
            inline=False,
        )

        embed.add_field(
            name="Conflict matchmaking",
            value=(
                "Getting caught playing with the same cheater 2+ times while "
                "ignoring warnings results in being **flagged and reported** as a "
                "cheater companion."
            ),
            inline=False,
        )

        embed.set_footer(text=self.sectionFooter(3))
        return embed

    def boostedEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="📈 Boosted Accounts & Marketplace Safety",
            description="Report boosting, and check before you buy.",
            color=discord.Color.red(),
        )

        embed.add_field(
            name="Report boosted accounts",
            value="Failure to report = **permanent ban** + cheater status.",
            inline=False,
        )

        embed.add_field(
            name="Watchlist",
            value=(
                "Reported accounts go on a watchlist. Any violation removes the "
                "mark and results in a ban."
            ),
            inline=False,
        )

        embed.add_field(
            name="Boosted mark requirements",
            value=(
                "• boosting must be **finished**\n"
                "• ✏️ **name change required** — no change, no mark\n"
                "• 🚫 no renewed cheat subscriptions"
            ),
            inline=False,
        )

        embed.add_field(
            name="Post-mark conduct",
            value="Playing with cheaters after getting a mark = **mark revoked** + potential ban.",
            inline=False,
        )

        embed.add_field(
            name="Buying accounts",
            value=(
                "Always check an account through ISAC before buying. Cheater flags "
                "**do not get removed after purchase**."
            ),
            inline=False,
        )

        embed.set_footer(text=self.sectionFooter(4))
        return embed

    def reputationEmbed(self) -> discord.Embed:
        embed = discord.Embed(
            title="⭐ Reputation Recovery & Ex-Cheater Status",
            description="A flag is not necessarily permanent, but earning it back takes time.",
            color=discord.Color.gold(),
        )

        embed.add_field(
            name="Ex-Cheater / Ex-Companion status",
            value=(
                "After a given time, close to a **full year** of clean behavior, "
                "players flagged as cheaters or cheater companions can apply to "
                "rehabilitate their reputation and become verified **Ex-Cheaters** "
                "or **Ex-Companions**. This is handled per game, independently."
            ),
            inline=False,
        )

        embed.add_field(
            name="Evidence archiving policy",
            value=(
                "Upon successful reputation recovery the original evidence is "
                "**not deleted**, but it is permanently **hidden** from public view."
            ),
            inline=False,
        )

        embed.add_field(
            name="Helping others get status",
            value=(
                "If you vouch for someone, you are responsible for them. If they "
                "cheat again or play with cheaters, **both** of you get banned."
            ),
            inline=False,
        )

        embed.set_footer(text=self.sectionFooter(5))
        return embed

    async def main(self) -> None:
        await self.response.send(self.botsEmbed())
        await self.response.send(self.gameIndependenceEmbed())
        await self.response.send(self.reportingEmbed())
        await self.response.send(self.boostedEmbed())
        await self.response.send(self.reputationEmbed())
