from discord.ext import commands
from core.Logger import Logger

class AnotherTask:
    def __init__(self, bot: commands.Bot, logger: Logger) -> None:
        self.bot: commands.Bot = bot
        self.logger: Logger = logger

    async def main(self) -> None:
        self.logger.info("Task: AnotherTask has started...")
