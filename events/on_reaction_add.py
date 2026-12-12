from discord.ext import commands

from core.Logger import Logger


class OnReactionAdd:
    """
    Runs on discord.py's on_reaction_add event.

    Needs the guild_reactions or dm_reactions intent (INTENTS in .env).
    """

    def __init__(self, reaction, user, bot: commands.Bot) -> None:
        self.reaction = reaction
        self.user = user
        self.bot: commands.Bot = bot
        self.logger = Logger("Event: OnReactionAdd").get_logger()

    async def main(self) -> None:
        self.logger.info("on_reaction_add")
