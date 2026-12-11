from core.Cache import Cache
from core.Logger import Logger
from core.Config import Config


class PublishLog:
    def __init__(self):
        self.cache = Cache()
        self.logger = Logger("PublishLog").get_logger()
        config = Config()

        self.queue_name = config.env().get("REDIS_LOGGING_QUEUE", "string", "bot-logs")

    def publish_to_queue(self, data: str) -> None:
        if not data:
            self.logger.warning(
                "Nothing provided, so cannot enqueue anything for logging."
            )
            return

        result = self.cache.enqueue_item(queue_name=self.queue_name, item=data)
        if result["status"]:
            self.logger.info(f"Published data to queue '{self.queue_name}': {data}")
        else:
            self.logger.error(
                "Unable to publish data to queue: "
                + self.queue_name
                + ", got error: "
                + result["error"]
            )
