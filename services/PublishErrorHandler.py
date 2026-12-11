from typing import Optional

from discord.ext import commands

from core.Config import Config
from core.Logger import Logger
from models.BotError import BotError
from services.PublishLog import PublishLog
from utils.message_wrapper import MessageWrapper


class PublishErrorHandler:
    """
    ISAC v2: publishes errors to the Redis log queue and stores them in the
    BotError table.

    Ported from the ISAC bot's customised core/ErrorHandler.py. The core
    ErrorHandler already writes the error and traceback to the local logger.
    """

    def __init__(
        self,
        context: commands.Context | None,
        error: str,
        traceback: str,
        logger: Logger,
        message_wrapper: MessageWrapper | None = None,
    ) -> None:
        self.context: Optional[commands.Context] = context
        self.error: str = error
        self.traceback: str = traceback
        self.logger: Logger = logger
        self.message_wrapper: Optional[MessageWrapper] = message_wrapper

        message = getattr(context, "message", None)
        self.message_content: Optional[str] = getattr(message, "content", None)
        self.publish_log: PublishLog = PublishLog()
        self.config: Config = Config()

    def main(self) -> None:
        # Publish to queue
        self.publish_log.publish_to_queue(f"[ErrorHandler] {self.error}")
        self.publish_log.publish_to_queue(
            f"[ErrorHandler] Traceback:\n{self.traceback}"
        )

        # Save to DB if possible
        if self.message_wrapper:
            try:
                BotError.create(
                    {
                        "bot_variant": self.config.env().get("BOT_VARIANT"),
                        "discord_user_id": self.message_wrapper.get_author_id() or 0,
                        "discord_server_id": self.message_wrapper.get_guild_id() or 0,
                        "channel_id": self.message_wrapper.get_channel_id() or 0,
                        "channel_name": self.message_wrapper.get_channel_name() or None,
                        "message": self.message_content or "",
                        "error": self.error,
                        "traceback": self.traceback,
                    }
                )
            except Exception as e:
                db_error = f"[ErrorHandler] Failed to save BotError: {e}"
                self.logger.error(db_error)
                self.publish_log.publish_to_queue(db_error)
