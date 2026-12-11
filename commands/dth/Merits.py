from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.IsacApi import IsacApiWrapper
from utils.format_number import FormatNumber
import discord
from typing import Optional


class Merits:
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

        self.isac_api: IsacApiWrapper = IsacApiWrapper()
        self.format_number: FormatNumber = FormatNumber()

    def generate_merit_embed(self, data: dict):
        if not data.get("status", False):
            return discord.Embed(
                title="Error",
                description="No merits found or data unavailable.",
                color=discord.Color.red(),
            )

        merits = data.get("data", {})

        embed = discord.Embed(
            title="Automatic Merit System Overview",
            description="The merit list and their requirements.",
            color=discord.Color.gold(),
        )

        for key, merit in merits.items():
            friendly_name = merit.get("friendly-name", "Unknown Merit")
            description = merit.get("description", "No description available.")
            condition = merit.get("condition", "unknown")
            value = merit.get("value", 0)

            if condition == "larger-or-equal":
                human_condition = (
                    f"You need to have at least {self.format_number.format(value)}."
                )
            elif condition == "smaller-or-equal":
                human_condition = (
                    f"You need to have no more than {self.format_number.format(value)}."
                )
            elif condition == "larger":
                human_condition = (
                    f"You need to have more than {self.format_number.format(value)}."
                )
            elif condition == "smaller":
                human_condition = (
                    f"You need to have fewer than {self.format_number.format(value)}."
                )
            else:
                human_condition = f"Condition unknown ({condition})."

            embed.add_field(
                name=f"**{friendly_name}**",
                value=(f"{description}\n" f"{human_condition}"),
                inline=False,
            )

        embed.set_footer(text="ISAC v2")
        return embed

    async def main(self) -> None:
        merits: dict = self.isac_api.retrieve_merits()

        if not merits["status"]:
            await self.response.send("```There was an issue retrieving merits.```")
            return

        await self.response.send(self.generate_merit_embed(merits))
