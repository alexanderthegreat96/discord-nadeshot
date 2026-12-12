from core.Logger import Logger
from services.ServerMap import ServerMap
from utils.message_wrapper import MessageWrapper

from utils.guild_wrapper import GuildWrapper
from utils.channel_wrapper import ChannelWrapper
from utils.member_wrapper import MemberWrapper


class OnMessageEdit:
    def __init__(self, before, after, bot):
        self.before = before
        self.after = after
        self.bot = bot

        self.logger = Logger("Event: OnMessageEdit").get_logger()

        self.message_wrapper_before = MessageWrapper(self.before)
        self.message_wrapper_after = MessageWrapper(self.after)

        self.guild_wrapper = GuildWrapper(self.before.guild)
        self.channel_wrapper = ChannelWrapper(self.before.channel)
        self.member_wrapper = MemberWrapper(self.before.author)

    async def main(self):
        # Without MESSAGE_CONTENT the text is empty, so don't log the message.
        if self.bot.intents.message_content:
            self.logger.info(
                f"Message: {self.message_wrapper_before.get_content()} was changed to: {self.message_wrapper_after.get_content()}"
            )

        try:
            server_map: ServerMap = ServerMap(
                message_wrapper_before=self.message_wrapper_before,
                message_wrapper_after=self.message_wrapper_after,
                channel_wrapper=self.channel_wrapper,
                member_wrapper=self.member_wrapper,
                guild_wrapper=self.guild_wrapper,
                event="update",
                include_message=self.bot.intents.message_content,
            )

            server_map.send_to_queue()
        except Exception as e:
            self.logger.error(f"Unable to publish message update to queue. Error: {e}")
