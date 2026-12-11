import json

from discord.ext import commands

from core.Logger import Logger
from models.CommandLog import CommandLog
from utils.message_wrapper import MessageWrapper


class PublishCommandLogger:
    """
    ISAC v2: stores every executed command in the CommandLog table.

    Ported from the ISAC bot's customised core/CommandLogger.py. For slash
    commands the message content is the equivalent typed command
    (e.g. "/dth kill bob"), set by the core before logging.
    """

    def __init__(
        self,
        logger: Logger,
        context: commands.Context,
        command_data: dict | None,
        message_wrapper: MessageWrapper | None = None,
        bot_variant: str = "default-bot-variant",
    ) -> None:
        self.logger: Logger = logger
        self.context: commands.Context = context
        self.command_data: dict | None = command_data
        self.message_wrapper: MessageWrapper | None = message_wrapper
        self.bot_variant: str = bot_variant

    def main(self) -> None:
        message_wrapper = self.message_wrapper or MessageWrapper(self.context.message)
        CommandLog.create(
            {
                "bot_variant": self.bot_variant,
                "discord_user_id": message_wrapper.get_author_id() or 0,
                "discord_server_id": message_wrapper.get_guild_id() or 0,
                "message": message_wrapper.get_content() or "No content",
                "command_data": json.dumps(self.command_data),
            }
        )
