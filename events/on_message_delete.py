from core.Logger import Logger
from utils.channel_wrapper import ChannelWrapper
from utils.guild_wrapper import GuildWrapper
from utils.member_wrapper import MemberWrapper
from utils.message_wrapper import MessageWrapper
from services.ServerMap import ServerMap


class OnMessageDelete:
    def __init__(self, message, bot):
        self.message = message
        self.bot = bot
        self.logger = Logger("Event: OnMessageDelete").get_logger()

        self.message_wrapper = MessageWrapper(self.message)

        # Initialize wrappers for structured access
        self.message_wrapper = MessageWrapper(message)
        self.guild_wrapper = GuildWrapper(message.guild)
        self.channel_wrapper = ChannelWrapper(message.channel)
        self.member_wrapper = MemberWrapper(message.author)

        # Pre-fetch message data for logging
        self.message_data = self.message_wrapper.get_message_info()

    async def main(self):
        # Without MESSAGE_CONTENT the text is empty, so don't log the message.
        if self.bot.intents.message_content:
            self.logger.warning(
                f"User: {self.message_wrapper.get_author_name()} deleted message: {self.message_wrapper.get_message_info()}."
            )

        try:
            server_map: ServerMap = ServerMap(
                message_wrapper=self.message_wrapper,
                channel_wrapper=self.channel_wrapper,
                member_wrapper=self.member_wrapper,
                guild_wrapper=self.guild_wrapper,
                event="delete",
                include_message=self.bot.intents.message_content,
            )

            server_map.send_to_queue()
        except Exception as e:
            self.logger.error(
                f"Unable to publish message deletion to queue. Error: {e}"
            )
