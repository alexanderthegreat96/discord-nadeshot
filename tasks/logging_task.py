from core.Cache import Cache
from services.Mongo import Mongo
from core.Config import Config
from services.DiscordApi import DiscordApi
from services.MongoLogger import MongoLogger
import time


class LoggingTask:
    def __init__(self, bot, logger):
        self.bot = bot
        self.logger = logger
        self.cache = Cache()
        self.mongo = Mongo().get_client()
        self.api_actions = DiscordApi()
        config = Config()

        self.queue_name = config.env().get("REDIS_LOGGING_QUEUE", "string", "bot-logs")
        self.discord_logging_db = config.env().get(
            "MONGO_LOGGING_DB", "string", "isac_v2_logging"
        )
        self.discord_logging_collection = config.env().get(
            "MONGO_LOGGING_COLLECTION", "string", "bot_logs"
        )

        self.discord_logs_channel_id = config.env().get(
            "DISCORD_LOGS_CHANNEL_ID", kind="int", default=0
        )
        self.discord_bot_name = config.env().get("BOT_NAME", default="Nadeshot")

        self.mongo_logger: MongoLogger = MongoLogger()

    def log(self, data: any):
        send = f"```[{self.discord_bot_name}] [Log]: {data}```"
        return self.api_actions.send_message_to_channel(
            self.discord_logs_channel_id, send
        )

    def process_queue(self):
        """Process the Redis queue in a separate thread."""
        logs = []

        def process_msg(data):
            if data:
                msg = {"content": data, "type": self.queue_name}
                logs.append(msg)
                self.logger.info(f"Message processed from queue: {data}")

        self.cache.process_queue(self.queue_name, process_msg)

        if logs:
            self.mongo_logger.log(logs)
            for log_entry in logs:
                msg_result = self.log(log_entry["content"])
                if not msg_result["status"] and msg_result["code"] == 403:
                    return
                time.sleep(1)

    async def main(self):
        self.logger.info("Task: LoggingTask has started...")

        if self.discord_logs_channel_id != 0:
            self.logger.info(
                f"Will use discord logs channel: {self.discord_logs_channel_id}"
            )
            self.process_queue()

        self.logger.info("Task: LoggingTask has finished.")
