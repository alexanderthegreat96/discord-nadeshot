from discord.ext import commands
from core.Logger import Logger
from services.ServerMap import ServerMap


class ServerMapTask:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        self.server_map: ServerMap = ServerMap(use_for_queue=True)

    async def main(self):
        self.logger.info("Task: ServerMapTask has started...")
        self.server_map.process_queue()
