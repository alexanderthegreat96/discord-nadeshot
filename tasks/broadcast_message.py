from services.QueueMessageProcessor import QueueMessageProcessor
from services.DiscordApi import DiscordApi


class BroadcastMessage:
    def __init__(self, bot, logger):
        self.bot = bot
        self.logger = logger
        self.discord_api: DiscordApi = DiscordApi()
        self.queue_processor: QueueMessageProcessor = QueueMessageProcessor(self.logger)

    def message_handler(self, message: str, channel_id: int) -> None:
        if message and channel_id:
            result = self.discord_api.send_message_to_channel(channel_id, message)
            if not result["status"]:
                self.logger.error(
                    f"Unable to broadcast message to channel {channel_id}. Error: "
                    + result["error"]
                )

    async def main(self):
        self.logger.info("Task: BroadcastMessage has started...")
        self.queue_processor.process_queue(
            "REDIS_BROADCAST_MESSAGE_QUEUE", self.message_handler, False
        )
