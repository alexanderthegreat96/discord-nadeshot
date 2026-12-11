import asyncio
import json
from typing import Union, List, Dict

from discord.ext import commands

from core.Logger import Logger
from services.QueueMessageProcessor import QueueMessageProcessor
from services.DiscordApi import DiscordApi
from core.EnvParser import is_json
from services.MongoLogger import MongoLogger


class SendMessagesTask:
    """
    A task that reads messages from a Redis queue and sends them to either
    direct messages or channels based on the message payload.
    """

    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        self.api_actions: DiscordApi = DiscordApi()
        self.processor: QueueMessageProcessor = QueueMessageProcessor(self.logger)
        self.mongo_logger: MongoLogger = MongoLogger()

    def _parse_json_message(self, raw_message: str) -> Dict:
        """
        Attempt to parse a raw JSON string into a dictionary.
        If invalid JSON, logs a warning and returns an empty dict.
        """
        if not is_json(raw_message):
            self.logger.info(f"Message is NOT valid JSON: {raw_message}. Skipping...")
            return {}
        return json.loads(raw_message)

    async def main(self):
        """
        Main entry point for processing and sending messages from the queue.
        This method:
          1. Fetches messages from Redis.
          2. Parses each message.
          3. Determines message type and prepares content.
          4. Calls the appropriate API methods to send the message.
        """

        # 1. Fetch messages from the queue
        messages: List[Dict] = self.processor.process_queue(
            queue_name_env_key="REDIS_GENERAL_MESSAGE_QUEUE",
            process_function=self._parse_json_message,  # parse JSON
            is_unique=False,
        )

        if not messages:
            self.logger.info("No messages to send.")
            return

        # 2. Iterate over each message
        for message_data in messages:
            # Check if parsing returned a valid dict
            if not isinstance(message_data, dict) or not message_data:
                msg = f"Message content must be a non-empty dictionary. Got: {message_data}"
                self.logger.info(msg)
                self.mongo_logger.log({"content": msg, "type": "general-messages"})
                continue

            try:
                message_type: str = message_data.get("message_type")
                channel_id: int = message_data.get("channel_id", 0)
                user_id: int = message_data.get("user_id", 0)
                content: Union[str, Dict] = message_data.get("to_send")

                # 2a. Validate required fields
                if message_type not in ["direct_message", "regular_message"]:
                    msg = (
                        f"Invalid message_type. Must be 'direct_message' or 'regular_message'. "
                        f"Got: {message_type}"
                    )
                    self.logger.info(msg)
                    self.mongo_logger.log({"content": msg, "type": "general-messages"})
                    continue

                if not content:
                    self.logger.info("Message content was empty. Skipping...")
                    continue

                to_send = content

                # 2c. Dispatch message
                if message_type == "direct_message" and user_id:
                    # Direct message to a specific user
                    if isinstance(to_send, dict):
                        self.api_actions.send_embed_to_dm(
                            user_id=user_id, embed=to_send
                        )
                    else:
                        self.api_actions.send_dm(user_id=user_id, data=to_send)
                else:
                    # Regular message to a channel
                    if isinstance(to_send, dict):
                        self.api_actions.send_embed_to_channel(
                            channel_id=channel_id, embed=to_send
                        )
                    else:
                        self.api_actions.send_message_to_channel(
                            channel_id=channel_id, data=to_send
                        )

            except Exception as e:
                error_msg = (
                    f"There was an issue processing message: {message_data}. Error: {e}"
                )
                self.logger.error(error_msg)
                self.mongo_logger.log(
                    {"content": error_msg, "type": "general-messages"}
                )

            # 3. Sleep to avoid spamming or hitting rate limits
            await asyncio.sleep(1.5)
