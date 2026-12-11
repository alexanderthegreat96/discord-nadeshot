import json
from services.QueueMessageProcessor import QueueMessageProcessor
from core.Logger import Logger
from core.Config import Config
from factory.EmbedFactory import EmbedFactory
from factory.MessageFactory import MessageFactory


class PublishMessage:
    def __init__(self):
        self.logger = Logger("PublishMessage").get_logger()
        self.processor: QueueMessageProcessor = QueueMessageProcessor(self.logger)
        self.queue_name: str = "REDIS_GENERAL_MESSAGE_QUEUE"

    def send_dm_message(self, user_id: int, message: any) -> None:
        message_content: dict = MessageFactory.create_direct_message(
            user_id=user_id, to_send=message
        )
        self.__publish_to_queue(json.dumps(message_content))

    def send_message_to_channel(
        self, server_id: int, channel_id: int, message: any
    ) -> None:
        message_content: dict = MessageFactory.create_regular_message(
            server_id=server_id, channel_id=channel_id, to_send=message
        )

        self.__publish_to_queue(json.dumps(message_content))

    def __publish_to_queue(self, data: str) -> None:
        if not data:
            self.logger.warning(
                "Nothing provided, so cannot enqueue anything for logging."
            )
            return

        result = self.processor.send_to_queue(self.queue_name, data)
        if result["status"]:
            self.logger.info(f"Published data to queue '{self.queue_name}': {data}")
        else:
            self.logger.error(
                "Unable to publish data to queue: "
                + self.queue_name
                + ", got error: "
                + result["error"]
            )
