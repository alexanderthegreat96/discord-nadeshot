from discord.ext import commands
from core.Logger import Logger
from models.BannedServer import BannedServer
from models.LeftServer import LeftServer
from services.QueueMessageProcessor import QueueMessageProcessor
from services.PublishLog import PublishLog


class ScanBannedServers:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        self.queue_message_processor: QueueMessageProcessor = QueueMessageProcessor(
            self.logger
        )
        self.publish_log: PublishLog = PublishLog()

    async def main(self):
        self.logger.info("Task: ScanBannedServers has started...")

        servers = BannedServer.get()

        if not servers:
            self.logger.info("No banned servers found. Exiting...")
            return

        for server in servers:
            discord_server_id: int = server.discord_server_id
            is_permanent: int = server.is_permanent

            discord_server = server.discord_server or None

            if is_permanent == 0:
                self.logger.info(
                    f"Skipped server_id: {discord_server_id} as it isn't permanently banned."
                )

            if discord_server:
                if discord_server.left_server:
                    self.logger.info(
                        f"Skipped server_id: {discord_server_id} as the bot already left."
                    )
                    continue

            send = self.queue_message_processor.send_to_queue(
                "REDIS_SERVER_LEAVE_QUEUE",
                str(discord_server_id),
                True,
                str(discord_server_id),
            )

            if send["status"]:
                LeftServer.create({"discord_server_id": discord_server_id})

                self.publish_log.publish_to_queue(
                    f"Server: {discord_server_id} added to leave-queue due to being permanently banned."
                )
                self.logger.success(
                    f"Server: {discord_server_id} added to leave-queue due to being permanently banned"
                )

        self.logger.info("Finished processing banned servers.")
